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

from datetime import datetime, date
from pathlib import Path
from django.core.exceptions import MultipleObjectsReturned
import re
import copy
import xml.etree.ElementTree as ET
from django.utils import timezone
from lxml import etree

EPIC_XML_DIR = Path(__file__).resolve().parent / "xml"


def epic_xml_path(filename: str) -> str:
    path = EPIC_XML_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Epic XML template not found: {path}")
    return str(path)


def load_epic_xml(filename: str):
    return etree.parse(epic_xml_path(filename))
from collections import Counter
from django.core.exceptions import FieldDoesNotExist
from . import sdk_api as epic_methods


xml_commission_item = """
<d:CommissionItem xmlns:d="http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/_policy/_line/_producerbrokercommissions/">
    <d:CommissionAmount></d:CommissionAmount>
    <d:CommissionID></d:CommissionID>
    <d:CommissionPercent></d:CommissionPercent>
    <d:CommissionType></d:CommissionType>
    <d:Flag></d:Flag>
    <d:LookupCode></d:LookupCode>
    <d:OrderNumber></d:OrderNumber>
    <d:ProducerBrokerCode></d:ProducerBrokerCode>
    <d:ProductionCredit></d:ProductionCredit>
    <d:CommissionAgreementID></d:CommissionAgreementID>
    <d:ContractID></d:ContractID>
    <d:ContractName></d:ContractName>
    <d:ShareRevenueAgencyCode></d:ShareRevenueAgencyCode>
    <d:ShareRevenueAgencyID></d:ShareRevenueAgencyID>
    <d:ShareRevenueAgencyName></d:ShareRevenueAgencyName>
    <d:ShareRevenueBranchCode></d:ShareRevenueBranchCode>
    <d:ShareRevenueBranchID></d:ShareRevenueBranchID>
    <d:ShareRevenueBranchName></d:ShareRevenueBranchName>
    <d:ShareRevenueDepartmentCode></d:ShareRevenueDepartmentCode>
    <d:ShareRevenueDepartmentID></d:ShareRevenueDepartmentID>
    <d:ShareRevenueDepartmentName></d:ShareRevenueDepartmentName>
    <d:ShareRevenuePercent></d:ShareRevenuePercent>
    <d:ShareRevenueProfitCenterCode></d:ShareRevenueProfitCenterCode>
    <d:ShareRevenueProfitCenterID></d:ShareRevenueProfitCenterID>
    <d:ShareRevenueProfitCenterName></d:ShareRevenueProfitCenterName>
    <d:PrBrLineCommissionAnnualized></d:PrBrLineCommissionAnnualized>
    <d:PrBrLineCommissionEstimated></d:PrBrLineCommissionEstimated>
    <d:OverrideCommissionAgreementPercentageOrAmount></d:OverrideCommissionAgreementPercentageOrAmount>
    <d:UseCommissionAgreement></d:UseCommissionAgreement>
</d:CommissionItem>
"""

xml_service_summary = """
<c:ServiceSummaryItem>
  <c:Action></c:Action>
  <c:Description></c:Description>
  <c:EffectiveDate></c:EffectiveDate>
  <c:EnteredDate></c:EnteredDate>
  <c:ServiceSummaryID></c:ServiceSummaryID>
  <c:ServiceSummaryVersion></c:ServiceSummaryVersion>
  <c:Stage></c:Stage>
  <c:StageChangedDate></c:StageChangedDate>
</c:ServiceSummaryItem>
"""


def recursively_empty(e):
    if e.text is not None:
        return False
    return all((recursively_empty(c) for c in e.iterchildren()))


def get_namespaces(xml):
    namespaces = {}
    xml_str = None
    try:
        xml_str = etree.tostring(xml, encoding='unicode')
    except:
        pass
    ns_list = re.findall(r'xmlns:(.*?)=(".*?")', xml_str)
    for each in ns_list:
        namespaces[each[0]] = each[1].replace('"', '')
    return namespaces


def clean_xml(xml):
    context = etree.iterwalk(xml.getroot())
    for action, elem in context:

        elem.tail = None

        if elem.text is not None:
            elem.text = elem.text.replace('\n', '').strip()
            if elem.text == '':
                elem.text = None

        parent = elem.getparent()
        if recursively_empty(elem):
            parent.remove(elem)

    root = xml.getroot()
    for element in root.xpath(".//*[not(node())]"):
        element.getparent().remove(element)

    return xml


def get_nodes_by_object_type(object_type, xml):
    xml_tags = []
    namespaces = get_namespaces(xml)
    for namespace in namespaces.values():
        try:
            temp_tags = xml.findall(f'.//{{{namespace}}}{object_type}', namespaces=namespaces)
            if len(temp_tags) > 0:
                xml_tags = temp_tags
        except AttributeError:
            pass
        except KeyError:
            pass
    return xml_tags


def check_for_errors(xml):
    faultstring = None
    try:
        expr = "//*[local-name() = $name]"
        faultstring = xml.xpath(expr, name=f'faultstring')[0].text
    except IndexError:
        return None
    if faultstring is not None:
        return faultstring
    else:
        return None


def is_xml_message_empty(object_type, xml):
    nsmap = get_namespaces(xml)
    xml_tags = []
    for prefix, namespace in nsmap.items():
        if len(xml_tags) == 0:
            try:
                temp_tags = xml.findall(f'.//{prefix}:{object_type}', namespaces=nsmap)
                if len(temp_tags) > 0:
                    xml_tags = temp_tags
            except AttributeError:
                pass
    if len(xml_tags) > 0:
        return False
    else:
        return True


def convert_xml_to_model(xml, object_type, epic_model=None):
    # First, get the parent node for the object in question:
    def get_xml_nodes_by_object_type(xml, object_type):
        xml_tags = []
        nsmap = get_namespaces(xml)
        for prefix, namespace in nsmap.items():
            if len(xml_tags) == 0:
                try:
                    temp_tags = xml.findall(f'.//{prefix}:{object_type}', namespaces=nsmap)
                    if len(temp_tags) == 0:
                        temp_tags = xml.xpath(f'/{prefix}:{object_type}', namespaces=nsmap)
                    if len(temp_tags) > 0:
                        xml_tags = temp_tags
                except AttributeError:
                    pass

        if len(xml_tags) == 0:
            expr = ""
        return xml_tags

    def check_exceptions(key):
        exceptions = {
            'CarrierResponse': 'CarrierSubmission'
        }
        if key in exceptions.keys():
            return exceptions[key]
        else:
            return key

    # Epic will have non-unique ID fields for different objects. This will be an issue! If we share an instance, we'll
    # have to figure out a way to create a key field that matches Epic and can be found in our DB.
    # Each Epic Customer will have their own database and each object ID can be reused for each of them.
    # Need to update the ID logic to process XML that DO NOT have a corresponding ID field. I.e. ActivityCode, which has
    # a code but not a unique ActivityCodeID.
    def get_model_from_xml_id_field(xml, object_type):
        model_class = epic_methods.classes[object_type]
        object_type = check_exceptions(object_type)
        id_field = object_type + "ID"
        object_id = None
        nsmap = get_namespaces(xml)
        for prefix in nsmap.keys():
            if object_id is None:
                try:
                    temp_tag = xml.find(f'.//{prefix}:{id_field}', namespaces=nsmap)
                    if temp_tag is not None:
                        object_id = temp_tag.text
                except AttributeError:
                    pass
        if object_id is None:
            try:
                expr = "//*[local-name() = $name]"
                temp_tag = xml.xpath(expr, name=f'{id_field}')[0]
                if temp_tag is not None:
                    object_id = temp_tag.text
            except AttributeError:
                object_id = None

        my_filter = {id_field: object_id}
        try:
            epic_model, created = model_class.objects.get_or_create(**my_filter)
        except MultipleObjectsReturned:
            epic_model = model_class.objects.filter(**my_filter).first()
        return epic_model

    def match_xml_field_to_model(epic_model, tag):
        tag_name = tag.tag.split('}')[1]
        if tag is not None:
            if tag.text is not None and tag.text != '':
                text_value = tag.text.strip().replace('\n', '')
                try:
                    if epic_model._meta.get_field(tag_name):
                        if text_value == 'false' or text_value == 'No':
                            setattr(epic_model, tag_name, False)
                        elif text_value == 'true' or text_value == 'Yes':
                            setattr(epic_model, tag_name, True)
                        elif epic_model._meta.get_field(tag_name).get_internal_type() == 'DateTimeField':
                            timestamp = datetime.strptime(text_value.split('.')[0], "%Y-%m-%dT%H:%M:%S")
                            if text_value != '0001-01-01T00:00:00':
                                tz = timezone.get_current_timezone()
                                timzone_datetime = timezone.make_aware(timestamp, tz, True)
                            else:
                                timzone_datetime = None
                            setattr(epic_model, tag_name, timzone_datetime)
                        elif epic_model._meta.get_field(tag_name).get_internal_type() == 'DateField':
                            date = datetime.strptime(text_value.split('T')[0], "%Y-%m-%d")
                            setattr(epic_model, tag_name, date)
                        elif epic_model._meta.get_field(tag_name).get_internal_type() == 'IntegerField':
                            setattr(epic_model, tag_name, int(text_value))
                        elif text_value == '':
                            setattr(epic_model, tag_name, None)
                        else:
                            # print(f'VALUES:     {str(epic_model._meta.get_field(tag_name))} {tag_name} {text_value}')
                            setattr(epic_model, tag_name, text_value)
                except FieldDoesNotExist:
                    print(f'EXCEPTION: {tag_name} {text_value} - {FieldDoesNotExist}')
                except Exception:
                    print(f'EXCEPTION: {tag_name} {text_value} - {Exception}')
            else:
                setattr(epic_model, tag_name, None)
        else:
            print(tag_name + 'is None')
        return epic_model

    # Match the fields in the XML to the fields in the model
    # This should be a 1 to 1 match between the XML and Model
    # Maybe this can process a list of XML and a list of child models.
    def iterate_xml_to_model_fields(epic_model, xml):
        for element in list(xml):
            if len(list(element)) == 0:
                epic_model = match_xml_field_to_model(epic_model, element)
            else:
                # 1. Get ALL the elements that match the child element (even if it is 1)
                #    For example, there are many to one NoteItems to Notes. As this iterates, when it finds Notes,
                #    it will process 1, but when it finds NoteItems, we need to get ALL NoteItems, then process
                #    all as a list. So, I guess the approach is to treat each child as if it were always a list
                tag_name = element.tag.split('}')[1]
                set_name = tag_name.lower() + '_set'
                child_model = getattr(epic_model, set_name).model
                xml_children = get_xml_nodes_by_object_type(xml, child_model._meta.object_name)
                model_children = getattr(epic_model, set_name).all().order_by('id')

                if len(xml_children) > 0:
                    i = 0
                    for child_xml in xml_children:
                        try:
                            model_child = list(model_children)[i]
                        except IndexError:
                            model_child = child_model()
                            setattr(model_child, epic_model._meta.object_name + '_id', epic_model.id)
                            model_child.save()
                        model_child = iterate_xml_to_model_fields(model_child, child_xml)
                        model_child.save()
                        xml.remove(child_xml)
                        i += 1
        return epic_model

    # START HERE
    # 1. Get model for definitions
    # if epic_model is None:
    #     lookup_model = epic_methods.classes[object_type]

    # 2. Get Parent XML Node (note, there might be multiple objects in the same xml), which is why this will return a list.
    master_xml_list = get_xml_nodes_by_object_type(xml, object_type.capitalize())
    if len(master_xml_list) > 0:
        # 3. Iterate through each parent/master element
        for master_node in master_xml_list:
            # 4. Get the ID field from the master node and use it to lookup the model in the database
            epic_model = get_model_from_xml_id_field(master_node, object_type)
            epic_model = iterate_xml_to_model_fields(epic_model, master_node)
            try:
                setattr(epic_model, 'SyncStatus', True)
                setattr(epic_model, 'SyncTimestamp', timezone.now())
            except AttributeError:
                pass
            epic_model.save()
        return epic_model
    else:
        return None


def convert_model_to_xml(model, action, xml=None):
    def model_fields_to_xml_node(model, xml):
        namespaces = get_namespaces(xml)
        for field in model._meta.get_fields():
            field_type = field.get_internal_type()
            if field_type not in ['ForeignKey', 'BigAutoField']:
                value = getattr(model, field.attname)
                if value is not None:
                    xml_tag = None

                    for prefix in namespaces.keys():
                        temp_tag = None
                        try:
                            temp_tag = xml.find(f'.//{prefix}:{field.attname}', namespaces=namespaces)
                        except AttributeError:
                            pass
                        if temp_tag is not None:
                            xml_tag = temp_tag

                    if xml_tag is not None:
                        if field.get_internal_type() == 'DateField':
                            xml_tag.text = getattr(model, field.attname).strftime('%Y-%m-%dT00:00:00')
                        elif field.get_internal_type() == 'DateTimeField':
                            try:
                                xml_tag.text = getattr(model, field.attname).strftime('%Y-%m-%dT%H:%M:%S')
                            except AttributeError:
                                try:
                                    xml_tag.text = getattr(model, field.attname)
                                except AttributeError:
                                    xml_tag.text = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
                        elif field.get_internal_type() == 'BooleanField':
                            xml_tag.text = "true" if getattr(model, field.attname) is True else "false"
                        elif getattr(model, field.attname) is None:
                            xml_tag.text = ""
                        else:
                            xml_tag.text = str(value)
        return xml

    # get the XML node...this is regardless of the number of children. The node should be the same.
    # For now, each object should have a corresponding XML node. I might need to add some error handling here
    # in the event there is not a match or something should intentionally be ignored.
    def get_xml_tag(_child):
        _child_xml = None
        namespaces = get_namespaces(xml)
        for ns_key, ns_value in namespaces.items():
            _xml_tag = xml.find(f'.//{ns_key}:{_child._meta.object_name}', namespaces=namespaces)
            if _xml_tag is not None:
                _child_xml = _xml_tag
        return _child_xml

    # Second, copy the number of elements so that the number of elements matches the number of children
    def copy_nodes_for_children(_children, _child_xml):
        if len(list(_children)) > 1:
            for _child in _children:
                _sibling = etree.fromstring(etree.tostring(_child_xml))
                _child_xml.getparent().append(_sibling)
        return _child_xml

    # Third, the number of XML nodes should match the number of children.
    # Now, need to iterate over the children and match to the corresponding XML node.
    def combine_model_and_xml(_children, _child_xml):
        namespaces = get_namespaces(xml)
        _children_xml = []
        for ns_key, ns_value in namespaces.items():
           if len(_children_xml) == 0:
                _children_xml = xml.findall(f'.//{ns_key}:{_children[0]._meta.object_name}', namespaces=namespaces)

        _children_xml.append(_child_xml)
        if len(_children_xml) > 0:
            n = 0
            for _child in _children:
                _child_xml = _children_xml[n]
                _child_xml = convert_model_to_xml(_child, action, _child_xml)
                n += 1
        return _child_xml

    if xml is None:
        xml = load_epic_xml(f'{action.lower()}_{model._meta.object_name.lower()}.xml')

    # This is going to iterate through the "regular" fields and not the related objects
    xml = model_fields_to_xml_node(model, xml)
    # Get list of related models:
    related_models = model._meta.related_objects

    # For each field, check to see if it is either a direct relation or a related_object,
    # get the XML node from the master XML
    # to pass to the model_fields_to_xml_node (field iterator)
    for _field in model._meta.get_fields():
        _field_type = _field.get_internal_type()
        if _field_type == 'ForeignKey':
            if _field in related_models:
                _name = _field.name + '_set'
                _children = getattr(model, _name).all()
                # In some cases, there is no XML for a related database object: i.e. Policy and Lines, but I don't want
                # to break the relationship in the database.
                if len(list(_children)) > 0:
                    _child_xml = get_xml_tag(_children[0])
                    if _child_xml is not None:
                        _child_xml = copy_nodes_for_children(_children, _child_xml)
                        _child_xml = combine_model_and_xml(_children, _child_xml)
            else:
                pass
    return xml


def update_commission_on_line_xml(agreement, line_xml):
    commission_item = etree.fromstring(xml_commission_item)

    nsmap = {
        'b': 'http://schemas.appliedsystems.com/epic/sdk/2017/02/_account/_policy/',
        'c': 'http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/_policy/_line/',
        'd': 'http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/_policy/_line/_producerbrokercommissions/'
    }

    # Remove existing commission items if any
    commissions = line_xml.find(f'.//c:Commissions', namespaces=nsmap)
    try:
        existing_commissions = commissions.find(f'.//d:CommissionItem', namespaces=nsmap)
        if existing_commissions is not None:
            for existing_commission in existing_commissions:
                existing_commission.getparent().remove(existing_commission)
    except AttributeError:
        pass

    commission_item.find(f'.//d:Flag', namespaces=nsmap).text = 'Insert'
    commission_item.find(f'.//d:OrderNumber', namespaces=nsmap).text = '1'
    commission_item.find(f'.//d:ProducerBrokerCode', namespaces=nsmap).text = 'BPAY'
    commission_item.find(f'.//d:CommissionAgreementID', namespaces=nsmap).text = str(agreement['AgreementID'])
    commission_item.find(f'.//d:ContractID', namespaces=nsmap).text = str(agreement['ContractID'])
    commission_item.find(f'.//d:UseCommissionAgreement', namespaces=nsmap).text = 'true'
    commission_item.find(f'.//d:ProductionCredit', namespaces=nsmap).text = '100'
    commission_item.find(f'.//d:LookupCode', namespaces=nsmap).text = agreement['BrokerLookupCode']

    if commissions is not None and commission_item is not None:
        commissions.append(commission_item)
        return line_xml
    else:
        return None


def update_estimated_on_line(line, line_xml):
    nsmap = {
        'b': 'http://schemas.appliedsystems.com/epic/sdk/2017/02/_account/_policy/',
        'c': 'http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/_policy/_line/',
        'd': 'http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/_policy/_line/_producerbrokercommissions/'
    }
    line_xml.find(f'.//b:EstimatedPremium', namespaces=nsmap).text = str(line.EstimatedPremium)
    line_xml.find(f'.//b:EstimatedCommission', namespaces=nsmap).text = str(line.EstimatedCommission)
    return line_xml


def copy_object_for_update(object_type, in_xml):
    out_xml = load_epic_xml(f'update_{object_type.lower()}.xml')
    out_nsmap = get_namespaces(out_xml)
    nodes = get_nodes_by_object_type(f'{object_type.capitalize()}', in_xml)
    if len(nodes) > 0:
        for node in nodes:
            for prefix in out_nsmap.keys():
                out_node = out_xml.find(f'.//{prefix}:{object_type.capitalize()}Object', namespaces=out_nsmap)
                if out_node is not None:
                    for element in node.getchildren():
                        out_node.append(etree.fromstring(etree.tostring(element)))
    return out_xml


def copy_get_xml_into_update_xml(object_type, get_xml):
    get_object_tag = None
    get_nsmap = get_namespaces(get_xml)
    for namespace in get_nsmap.values():
        if get_object_tag is None:
            try:
                temp_tag = get_xml.find(f'.//{{{namespace}}}{object_type}', namespaces=get_nsmap)
                if temp_tag is not None:
                    get_object_tag = temp_tag
            except AttributeError:
                pass

    update_xml = load_epic_xml(f'update_{object_type.lower()}.xml')
    update_nsmap = get_namespaces(update_xml)
    update_object_tag = None
    for namespace in update_nsmap.values():
        if update_object_tag is None:
            try:
                temp_tag = update_xml.find(f'.//{{{namespace}}}{object_type}Object', namespaces=update_nsmap)
                if temp_tag is not None:
                    update_object_tag = temp_tag
            except AttributeError:
                pass

    for _child in get_object_tag:
        update_object_tag.append(etree.fromstring(etree.tostring(_child)))
    return update_xml


def update_xml_value(xml, field_name, value):
    """
    TODO: This method assumes that the field name is unique. If there are multiple fields with the same name, it will
    overwrite the first [0]. I should change this to allow for multiple, but will worry about that later!
    :param xml:
    :param field:
    :param value:
    :return: xml

    """
    expr = "//*[local-name() = $name]"
    xml_tag = xml.xpath(expr, name=f"{field_name}")[0]
    if xml_tag is not None:
        if type(value) in [int, float, str]:
            xml_tag.text = str(value)
        elif value is None:
            xml_tag.text = ""
        elif type(value) == bool:
            xml_tag.text = "true" if value is True else "false"
        elif type(value) == date:
            xml_tag.text = value.strftime('%Y-%m-%dT00:00:00')
        elif type(value) == datetime:
            xml_tag.text = value.strftime('%Y-%m-%dT%H:%M:%S')
        else:
            xml_tag.text = str(value)
    return xml


def get_all_or_selected_from_commission_agreements(element_name, xml):
    element_list = []
    nsmap = get_namespaces(xml)
    nsmap['c'] = 'http://schemas.appliedsystems.com/epic/sdk/2011/12/_account/_commission/'
    nsmap['d'] = 'http://schemas.appliedsystems.com/epic/sdk/2009/07/_common/'
    try:
        all_or_selected = xml.find(f'.//b:{element_name.capitalize()}Value/c:AllSelectedOption/d:OptionName', namespaces=nsmap).text
        if all_or_selected == 'Selected':
            nsmap['c'] = 'http://schemas.appliedsystems.com/epic/sdk/2011/12/_account/_commission/'
            nsmap['d'] = 'http://schemas.appliedsystems.com/epic/sdk/2011/12/_account/_commission/_commoncriteria/'
            values = xml.findall(f'.//b:{element_name.capitalize()}Value/c:SelectedItemsValue/', namespaces=nsmap)
            if len(values) > 0:
                for value in values:
                    text = value.find('.//d:Code', namespaces=nsmap).text
                    element_list.append(text)
            else:
                element_list = None
        else:
            element_list.append(all_or_selected)
    except AttributeError:
        element_list = None
    return element_list


def convert_to_boolean(in_value):
    if in_value == 'true':
        out_value = True
    elif in_value == 'false':
        out_value = False
    else:
        out_value = None
    return out_value


def get_broker_payablecontract(xml):
    nsmap = get_namespaces(xml)
    # nsmap = {"a": "http://schemas.appliedsystems.com/epic/sdk/2011/12/_account/_common/"}
    contract_id = xml.find('.//a:PayableContractID', namespaces=nsmap).text
    return contract_id


def get_broker_commission_agreement(xml):
    nsmap = get_namespaces(xml)
    broker_commissions = get_nodes_by_object_type('BrokerCommission', xml)

    agreements = []

    for commission in broker_commissions:
        departments = get_all_or_selected_from_commission_agreements('Department', commission)
        status_codes = get_all_or_selected_from_commission_agreements('Status', commission)
        branches = get_all_or_selected_from_commission_agreements('Branch', commission)
        companies = get_all_or_selected_from_commission_agreements('Company', commission)

        nsmap['c'] = 'http://schemas.appliedsystems.com/epic/sdk/2011/12/_account/_commission/'
        open_effective_from = convert_to_boolean(commission.find('.//b:AgreementValue/c:OpenEffectiveFrom', namespaces=nsmap).text)
        open_effective_to = convert_to_boolean(commission.find('.//b:AgreementValue/c:OpenEffectiveTo', namespaces=nsmap).text)
        commission_percent = commission.find('.//b:AgreementValue/c:CommissionPercent', namespaces=nsmap).text
        commission_type_code = commission.find('.//b:AgreementValue/c:CommissionTypeCode', namespaces=nsmap).text
        description = commission.find('.//b:AgreementValue/c:Description', namespaces=nsmap).text
        effective_from_date = commission.find('.//b:AgreementValue/c:EffectiveFromDate', namespaces=nsmap).text
        effective_to_date = commission.find('.//b:AgreementValue/c:EffectiveToDate', namespaces=nsmap).text
        commission_id = commission.find('.//b:CommissionID', namespaces=nsmap).text

        agreement_types = []
        if commission.find('.//b:AgreementTypeValue/c:CommissionPayable', namespaces=nsmap).text == 'true':
            agreement_types.append('CommissionPayable')
        if commission.find('.//b:AgreementTypeValue/c:PremiumPayable', namespaces=nsmap).text == 'true':
            agreement_types.append('PremiumPayable')
        if commission.find('.//b:AgreementTypeValue/c:Receivable', namespaces=nsmap).text == 'true':
            agreement_types.append('Receivable')

        if branches is not None and ('AFF' in branches or 'All' in branches):
            agreement = {
                'CommissionPercent': commission_percent,
                'CommissionTypeCode': commission_type_code,
                'Description': description,
                'EffectiveFromDate': effective_from_date,
                'EffectiveToDate': effective_to_date,
                'OpenEffectiveFrom': open_effective_from,
                'OpenEffectiveTo': open_effective_to,
                'CommissionID': commission_id,
                'StatusCodes': status_codes,
                'Departments': departments,
                'AgreementID': commission_id,
                'Agency': 'PIA',
                'Branches': branches,
                'Companies': companies
            }
            agreements.append(agreement)

    return agreements


def get_key_fields_from_policy_xml(policy_xml) -> (int, int):
    account_id = policy_xml.find('.//{http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/}AccountID').text
    policy_id = policy_xml.find('.//{http://schemas.appliedsystems.com/epic/sdk/2011/01/_account/}PolicyID').text
    return int(account_id), int(policy_id)


def get_key_fields_from_line_xml(line_xml) -> (int, int):
    policy_id = line_xml.find('.//{http://schemas.appliedsystems.com/epic/sdk/2017/02/_account/_policy/}PolicyID').text
    line_id = line_xml.find('.//{http://schemas.appliedsystems.com/epic/sdk/2017/02/_account/_policy/}LineID').text
    return int(policy_id), int(line_id)

