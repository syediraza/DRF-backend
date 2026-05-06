"""
Author: Robert Dundas
License: Proprietary - Permissive use by Panorama for ARC integration only
Date: 6/12/2024
Copyright 2024 - All Rights Reserved

This code was written and is owned in its entirety, by Rob Dundas
It was added to this application for the purpose of expediting the
processing of records to and from the Epic SDK to Panorama's
proprietary application: ARC (an application I built).

All ownership, rights and privileges are retained by the author. Use
of the code is restricted to the API (Application Programming Interface)
integration between Epic (SDK) and the ARC application. Permission to use
this code by Panorama360/Panorama/PIA/Professional Insurance Associates
is restricted to this application and for this purpose. No other use, distribution,
resale, modification, or transfer is permitted without the expressed agreement
from the author.

The company recognizes that this specific program is separate and distinct
from other code within this application that was completed under a work-for-hire
contract. It was copied into this application to deliver a functional product
with tested programs as efficiently as possible.
"""
from urllib import request
import time
import os
from urllib.error import HTTPError, URLError
import re
from datetime import datetime
from urllib.request import Request, urlopen
from lxml import etree
import base64
import logging
from django.core.files.storage import default_storage
from django.conf import settings
from apps.core.models import AccountUser
import logging
from .models import EpicSDKConfiguration, SOAPAction
from . import xml_utilities
from apps.broker.models import Broker as EpicBroker
from apps.client.models import Client as EpicClient
from apps.company.models import Company as EpicCompany
from apps.policy.models import Policy as EpicPolicy
from apps.line.models import Line as EpicLine
from apps.line.models import Driver as EpicDriver
from apps.commissions.models import BrokerCommission as EpicBrokerCommission
from apps.attachments.models import Attachment as EpicAttachment, FileDetailItem
from apps.marketedpolicy.models import (MarketedPolicy as EpicMarketedPolicy, CarrierSubmission as EpicCarrierSubmission,
                                   CarrierResponse as EpicCarrierResponse)
from apps.activity.models import Activity as EpicActivity
from apps.activity.models import ActivityCode as EpicActivityCode
from apps.contact.models import Contact as EpicContact
from http.client import IncompleteRead

logger = logging.getLogger(__name__)


def extract_attachment_payload(soap_response: bytes) -> bytes:
    """Extract raw attachment bytes from a SOAP multipart MIME response."""
    if not soap_response:
        return b""

    boundary = None
    for line in soap_response.split(b"\r\n"):
        stripped = line.strip()
        if stripped.startswith(b"--") and len(stripped) > 2:
            boundary = stripped
            break

    if not boundary:
        return b""

    parts = soap_response.split(boundary)
    if len(parts) < 3:
        return b""

    message = parts[2]
    sep = message.find(b"\r\n\r\n")
    if sep == -1:
        sep = message.find(b"\n\n")
        if sep == -1:
            return b""
        body = message[sep + 2 :]
    else:
        body = message[sep + 4 :]

    body = body.rstrip(b"\r\n")
    end_marker = boundary + b"--"
    if end_marker in body:
        body = body.split(end_marker)[0]
    return body.rstrip(b"\r\n")


def save_attachment_payload(storage_name: str, payload: bytes) -> None:
    with default_storage.open(storage_name, "wb") as handle:
        handle.write(payload)


classes = {
    'Broker': EpicBroker,
    'Client': EpicClient,
    'Company': EpicCompany,
    'Policy': EpicPolicy,
    'Line': EpicLine,
    'BrokerCommission': EpicBrokerCommission,
    'Attachment': EpicAttachment,
    'MarketedPolicy': EpicMarketedPolicy,
    'CarrierSubmission': EpicCarrierSubmission,
    'Activity': EpicActivity,
    'CarrierResponse': EpicCarrierResponse,
    'Contact': EpicContact,
    'ActivityCode': EpicActivityCode,
    'Driver': EpicDriver,
}


def _to_xml_bytes(payload):
    if payload is None:
        return b""
    if isinstance(payload, bytes):
        return payload
    if isinstance(payload, str):
        return payload.encode("utf-8")
    return str(payload).encode("utf-8")


def _safe_fromstring(payload, context):
    parser = etree.XMLParser(recover=True, resolve_entities=False, no_network=True)
    try:
        return etree.fromstring(_to_xml_bytes(payload), parser=parser)
    except (etree.XMLSyntaxError, ValueError, TypeError) as exc:
        logger.exception("Failed to parse XML for %s: %s", context, exc)
        return None


def _xpath_first_text(xml, expr, name, context):
    try:
        nodes = xml.xpath(expr, name=name)
        if nodes:
            return nodes[0].text
    except (AttributeError, etree.XPathError, TypeError) as exc:
        logger.exception("XPath text lookup failed for %s (%s): %s", name, context, exc)
    return None


def _xpath_first_node(xml, expr, name, context):
    try:
        nodes = xml.xpath(expr, name=name)
        if nodes:
            return nodes[0]
    except (AttributeError, etree.XPathError, TypeError) as exc:
        logger.exception("XPath node lookup failed for %s (%s): %s", name, context, exc)
    return None


def get_sdk_params():
    au = AccountUser.objects.get(User=1)
    sdk_params = EpicSDKConfiguration.objects.get(Account=au.Account)
    return sdk_params


def update_header(xml):
    sdk_params = get_sdk_params()
    # hard-code admin for now
    nsmap = {
        'ns': 'http://schemas.appliedsystems.com/epic/sdk/2009/07/'
    }
    xml.find('.//ns:AuthenticationKey', namespaces=nsmap).text = sdk_params.Token
    xml.find('.//ns:DatabaseName', namespaces=nsmap).text = sdk_params.Database
    xml.find('.//ns:UserCode', namespaces=nsmap).text = sdk_params.UserCode
    return xml


def post_message(endpoint, xml, soapaction, host):
    payload = etree.tostring(xml, encoding='utf-8', method='xml')
    req = Request(url=endpoint,
                  data=payload,
                  headers={
                      'Accept-Encoding': 'gzip, deflate',
                      'Content-Type': 'text/xml',
                      'charset': 'UTF-8',
                      'SOAPAction': soapaction,
                      'Host': host,
                      'Connection': 'Keep-Alive',
                      'User-Agent': 'Apache-HttpClient/4.5.5 (Java/16.0.1)'
                  },
                  method='POST')
    response = None
    try:
        response = urlopen(req).read().decode()
    except URLError:
        time.sleep(1)
        try:
            response = urlopen(req).read().decode()
        except HTTPError as e:
            response = e.read().decode()
        except URLError:
            time.sleep(1)
            try:
                response = urlopen(req).read().decode()
            except URLError:
                time.sleep(1)
                try:
                    response = urlopen(req).read().decode()
                except HTTPError as e:
                    response = e.read().decode()
    except UnicodeDecodeError:
        with request.urlopen(req) as response:
            result = response.raw.read()
        print(response)
        payload = re.search('</s:Envelope>(.*)', str(result)).group(1)
        # attachment = base64.decodebytes(payload.encode())
        with open('download.msg', 'w') as file:
            file.write(payload)
    except TypeError as te:
        print(te)
    return response


def get_object(object_type, search_criteria):
    xml_filename = f'get_{object_type.lower()}.xml'
    xml = xml_utilities.load_epic_xml(xml_filename)
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'get_{object_type.lower()}')[0]
    nsmap = xml_utilities.get_namespaces(xml)

    for key, value in search_criteria.items():
        for url in nsmap.values():
            try:
                xml.find(f'.//{"{"+url+"}"}{key}', namespaces=nsmap).text = str(value)
            except AttributeError:
                pass
            except SyntaxError:
                pass

    xml = xml_utilities.clean_xml(xml)
    sdk_params = get_sdk_params()
    print(etree.tostring(xml))
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    if response:
        xml = _safe_fromstring(response, "get_object response")
        if xml is not None:
            print(etree.tostring(xml))
        return xml
    else:
        return None


def insert_object(_object):
    xml = xml_utilities.convert_model_to_xml(_object, 'insert')
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'insert_{_object._meta.object_name.lower()}').first()
    xml = xml_utilities.clean_xml(xml)
    sdk_params = get_sdk_params()
    print(etree.tostring(xml))
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    parsed_response = _safe_fromstring(response, "insert_object response")
    if parsed_response is None:
        message = "Unable to parse XML response for insert operation."
        setattr(_object, 'SyncMessage', message)
        messages.error(None, message)
        return False, _object

    print(etree.tostring(parsed_response, encoding='unicode'))
    xml = parsed_response
    result_id = None
    success = False
    expr = "//*[local-name() = $name]"
    result_name = f"Insert_{_object._meta.object_name.capitalize()}Result"
    result_id = _xpath_first_text(xml, expr, result_name, "insert_object result")
    if result_id is None:
        result_id = _xpath_first_text(xml, expr, "int", "insert_object fallback int")
    if result_id is None:
        success = False
        message = _xpath_first_text(xml, expr, "faultstring", "insert_object fault")
        if message is None:
            message = "Unspecified Error"
        setattr(_object, 'SyncMessage', message)
        logging.getLogger(__name__).error(f"Epic insert_object UnboundLocalError ({_object._meta.object_name}): {message}")

    if result_id:
        try:
            field_name = _object._meta.object_name + 'ID'
            setattr(_object, field_name, int(result_id))
            success = True
        except TypeError:
            success = False

        try:
            setattr(_object, 'SyncMessage', '')
        except Exception:
            pass

    return success, _object


def delete_object(object_type, search_criteria):
    xml_filename = f'delete_{object_type.lower()}.xml'
    xml = xml_utilities.load_epic_xml(xml_filename)
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'delete_{object_type.lower()}').first()
    nsmap = xml_utilities.get_namespaces(xml)

    for key, value in search_criteria.items():
        for url in nsmap.values():
            try:
                xml.find(f'.//{"{" + url + "}"}{key}', namespaces=nsmap).text = value
            except AttributeError:
                pass
            except SyntaxError:
                pass

    xml = xml_utilities.clean_xml(xml)
    print(etree.tostring(xml.getroot(), encoding='unicode'))
    sdk_params = get_sdk_params()
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    print(response)
    xml = _safe_fromstring(response, "delete_object response")
    if xml is None:
        logger.error("Delete operation returned an invalid XML response.")
        return None
    return xml


def update_model(object):
    # returns etree elementtree
    xml = xml_utilities.convert_model_to_xml(object, 'update')
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'update_{object._meta.object_name.lower()}').first()
    xml = xml_utilities.clean_xml(xml)
    print(etree.tostring(xml))
    sdk_params = get_sdk_params()
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    print(response)
    xml = _safe_fromstring(response, "update_model response")
    if xml is None:
        logger.error("Update model operation returned invalid XML.")
        return False
    nsmap = xml_utilities.get_namespaces(xml)

    for each in nsmap.values():
        try:
            response = xml.find(f'.//{{{each}}}Update_{object._meta.object_name.capitalize()}Response', namespaces=nsmap)
        except AttributeError:
            pass

    if response is not None:
        return True
    return False


def update_object(object_type, xml):
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'update_{object_type.lower()}').first()
    xml = xml_utilities.clean_xml(xml)
    print(etree.tostring(xml))
    sdk_params = get_sdk_params()
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    print(response)
    xml = _safe_fromstring(response, "update_object response")
    if xml is None:
        return False, "Unable to parse XML response"
    expr = "//*[local-name() = $name]"
    result_name = f"Update_{object_type.capitalize()}Response"
    result = _xpath_first_node(xml, expr, result_name, "update_object response")
    if result is not None:
        success = True
    else:
        result = _xpath_first_text(xml, expr, "faultstring", "update_object fault")
        if result is None:
            result = "Unspecified Error"
        success = False
    return success, result


def action_object(object_type: str, in_dict: dict):
    # object_type must match case to find the correct XML element
    xml = xml_utilities.load_epic_xml(f'action_{object_type.lower()}.xml')
    for key, value in in_dict.items():
        xml_utilities.update_xml_value(xml, key, value)
    xml = update_header(xml)
    soapaction = SOAPAction.objects.filter(Action=f'action_{object_type.lower()}').first()

    xml = xml_utilities.clean_xml(xml)
    print(etree.tostring(xml))
    sdk_params = get_sdk_params()
    response = post_message(endpoint=sdk_params.EndpointURL + soapaction.Endpoint,
                            xml=xml,
                            soapaction=soapaction.URL,
                            host=sdk_params.Host)
    print(response)
    xml = _safe_fromstring(response, "action_object response")
    if xml is None:
        return False, "Unable to parse XML response"
    expr = "//*[local-name() = $name]"
    result = _xpath_first_node(xml, expr, f"Action_{object_type}Response", "action_object response")
    if result is None:
        result = _xpath_first_node(xml, expr, f"Action_{object_type}Result", "action_object result")
    if result is not None:
        success = True
    else:
        result = _xpath_first_text(xml, expr, "faultstring", "action_object fault")
        if result is None:
            result = "Unspecified Error"
        success = False
    return success, result


def _resolve_attachment_file_name(attachment_id, attachment, file_detail_item):
    extension = file_detail_item.Extension if file_detail_item and file_detail_item.Extension else ''
    if extension and not extension.startswith('.'):
        extension = f'.{extension}'

    if file_detail_item and file_detail_item.FileName:
        return file_detail_item.FileName

    if attachment and attachment.Description:
        description = attachment.Description.strip()
        if extension and description.lower().endswith(extension.lower()):
            return description
        return f"{description}{extension}"

    return f"{attachment_id}{extension}"


def _fetch_attachment_payload_from_epic(AttachmentID, db=None) -> tuple[str, bytes]:
    """Download attachment bytes from Epic without writing to storage."""
    xml = xml_utilities.load_epic_xml('download_attachment_file.xml')
    xml.find('.//fil:AttachmentID', namespaces=xml_utilities.get_namespaces(xml)).text = AttachmentID
    xml = update_header(xml)

    if db is not None:
        nsmap = xml_utilities.get_namespaces(xml)
        xml.find('.//ns:DatabaseName', namespaces=nsmap).text = db

    file_detail_item = FileDetailItem.objects.filter(Files__Attachment__AttachmentID__exact=AttachmentID).first()

    if not file_detail_item:
        search_criteria = {'AttachmentID': AttachmentID}
        if db:
            search_criteria['DatabaseName'] = db

        file_xml = get_object(object_type='attachment', search_criteria=search_criteria)
        if file_xml is not None:
            xml_utilities.convert_xml_to_model(file_xml, 'Attachment')
        file_detail_item = FileDetailItem.objects.filter(Files__Attachment__AttachmentID__exact=AttachmentID).first()

    soapaction = SOAPAction.objects.filter(Action='download_attachment_file').first()
    xml = xml_utilities.clean_xml(xml)
    sdk_params = get_sdk_params()

    req = request.Request(
        url=sdk_params.EndpointURL + '/Attachments',
        data=etree.tostring(xml)
    )
    req.add_header('Content-Type', 'text/xml; charset=utf-8')
    req.add_header('SOAPAction', soapaction.URL)
    req.add_header('Host', sdk_params.Host)

    try:
        with request.urlopen(req) as fh:
            try:
                result = fh.read()
            except IncompleteRead as e:
                result = e.partial
    except (HTTPError, URLError) as e:
        raise FileNotFoundError(f"Failed to fetch attachment {AttachmentID} from API: {e}")

    payload = extract_attachment_payload(result)
    if not payload:
        raise FileNotFoundError(f"No attachment payload in Epic response for {AttachmentID}")

    attachment = EpicAttachment.objects.filter(AttachmentID=AttachmentID).first()
    file_name = _resolve_attachment_file_name(AttachmentID, attachment, file_detail_item)
    return file_name, payload


def fetch_attachment_file_bytes(AttachmentID, db=None) -> tuple[str, bytes]:
    """Return (file_name, raw_bytes) from Epic; never persists to disk."""
    return _fetch_attachment_payload_from_epic(AttachmentID, db)


def download_attachment_file(AttachmentID, db=None):
    """Legacy helper: fetch from Epic and persist under MEDIA downloads/."""
    file_name, payload = _fetch_attachment_payload_from_epic(AttachmentID, db)
    storage_name = f"downloads/{AttachmentID}/{file_name}"
    save_attachment_payload(storage_name, payload)
    return file_name

def upload_attachment_file(file_name):
    temp_file = default_storage.open(f'uploads/{file_name}', 'rb')
    upload = base64.encodebytes(temp_file.read())
    xml = xml_utilities.load_epic_xml('upload_attachment_file.xml')
    root = xml.getroot()
    expr = "//*[local-name() = $name]"
    file_data_stream = _xpath_first_node(root, expr, "FileDataStream", "upload_attachment_file payload node")
    if file_data_stream is None:
        logger.error("Upload attachment XML template missing FileDataStream node.")
        return None
    file_data_stream.text = upload
    soapaction = SOAPAction.objects.filter(Action='upload_attachment_file').first()
    sdk_params = get_sdk_params()
    xml = update_header(xml)
    xml = xml_utilities.clean_xml(xml)
    response = post_message(endpoint=f'{sdk_params.EndpointURL}{soapaction.Endpoint}', xml=xml, soapaction=soapaction.URL, host=sdk_params.Host)
    envelope_match = re.search('<s:Envelope(.+?)</s:Envelope>', str(response), re.DOTALL)
    if envelope_match is None:
        logger.error("Upload attachment response did not include SOAP envelope.")
        return None
    temp_xml = _safe_fromstring(envelope_match.group(0), "upload_attachment_file envelope")
    if temp_xml is None:
        return None
    expr = "//*[local-name() = $name]"
    ticket = _xpath_first_text(temp_xml, expr, 'Upload_Attachment_FileResult', "upload_attachment_file ticket")
    return ticket

def upload_attachment_file_from_bytes(file_bytes):
    upload = base64.encodebytes(file_bytes)

    xml = xml_utilities.load_epic_xml('upload_attachment_file.xml')
    root = xml.getroot()

    try:
        stream_nodes = root.xpath("//*[local-name()='FileDataStream']")
    except (AttributeError, etree.XPathError, TypeError) as exc:
        logger.exception("XPath lookup failed for FileDataStream node in upload_attachment_file_from_bytes: %s", exc)
        return None
    if not stream_nodes:
        logger.error("Upload attachment XML template missing FileDataStream node for byte upload.")
        return None
    stream_nodes[0].text = upload

    soapaction = SOAPAction.objects.filter(Action='upload_attachment_file').first()
    sdk_params = get_sdk_params()

    xml = update_header(xml)
    xml = xml_utilities.clean_xml(xml)

    response = post_message(
        endpoint=f'{sdk_params.EndpointURL}{soapaction.Endpoint}',
        xml=xml,
        soapaction=soapaction.URL,
        host=sdk_params.Host
    )

    envelope_match = re.search('<s:Envelope(.+?)</s:Envelope>', str(response), re.DOTALL)
    if envelope_match is None:
        logger.error("Upload attachment (bytes) response did not include SOAP envelope.")
        return None
    temp_xml = _safe_fromstring(envelope_match.group(0), "upload_attachment_file_from_bytes envelope")
    if temp_xml is None:
        return None
    ticket = None
    try:
        nodes = temp_xml.xpath("//*[local-name()='Upload_Attachment_FileResult']")
        if nodes:
            ticket = nodes[0].text
    except (AttributeError, etree.XPathError, TypeError) as exc:
        logger.exception("XPath lookup failed for upload_attachment_file_from_bytes ticket: %s", exc)

    return ticket

def update_timestamp(xml):
    nsmap = xml_utilities.get_namespaces(xml)
    timestamp_tag = None
    for key in nsmap.keys():
        if timestamp_tag is None:
            temp_tag = xml.find(f'.//{key}:Timestamp', namespaces=nsmap)
            if temp_tag is not None:
                timestamp_tag = temp_tag
    timestamp_tag.text = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]
    return xml


def email_attachment_file(AttachmentID, db=None, return_bytes=False):
    file_name, payload = _fetch_attachment_payload_from_epic(AttachmentID, db)
    if return_bytes:
        return file_name, payload

    storage_name = f"downloads/{AttachmentID}/{file_name}"
    save_attachment_payload(storage_name, payload)
    return file_name
