def calculate_policy_status(marketed_policy):
    submissions = marketed_policy.carriersubmission_set.all()

    if not submissions.exists():
        return {
            'status': 'Marketing Started',
            'class': 'bg-grey',
            'code': 'MPOL'
        }

    def normalize(status):
        if not status:
            return ''
        return status.lstrip('-*^> ').strip()

    BOUND_STATUSES = {
        'Bound Policy',
        'Completed',
    }

    QUOTED_STATUSES = {
        'Quoted & Attached',
        'Quote',
    }

    DECLINED_STATUSES = {
        'Declined',
        'Cancelled',
        'Blocked',
        'Branched Office Went Direct',
        'Declined by Carrier',
        'Closed',
    }

    NMI_STATUSES = {
        'Need more information requested',
        'NMI - Loss Runs Needed',
        'NMI - Waiting on Information from Affiliate/Client',
    }

    SUBMITTED_BLUE_STATUSES = {
        'Submitted',
        'In-Progress',
        'Submission Received',
    }

    SUBMITTED_YELLOW_STATUSES = {
        'Submitted to Market',
        'Quote BOR Processing',
    }

    total_count = submissions.count()
    declined_count = 0

    has_bound = False
    has_quoted = False
    has_nmi = False
    has_submitted_blue = False
    has_submitted_yellow = False

    for sub in submissions:
        status = normalize(sub.SubmissionStatus)

        if status in BOUND_STATUSES:
            has_bound = True
        elif status in QUOTED_STATUSES:
            has_quoted = True
        elif status in DECLINED_STATUSES:
            declined_count += 1
        elif status in NMI_STATUSES:
            has_nmi = True
        elif status in SUBMITTED_BLUE_STATUSES:
            has_submitted_blue = True
        elif status in SUBMITTED_YELLOW_STATUSES:
            has_submitted_yellow = True

    if has_bound:
        return {
            'status': 'Bound',
            'class': 'bg-success',
            'code': 'BD'
        }

    if has_quoted:
        return {
            'status': 'Quoted',
            'class': 'bg-purple',
            'code': 'QT'
        }

    if total_count > 0 and declined_count == total_count:
        return {
            'status': 'Declined',
            'class': 'bg-danger',
            'code': 'DC'
        }

    if has_nmi:
        return {
            'status': 'Need More Info',
            'class': 'bg-orange',
            'code': 'NMI'
        }

    if has_submitted_yellow:
        return {
            'status': 'Submitted to Market',
            'class': 'bg-yellow',
            'code': 'STM'
        }

    if has_submitted_blue:
        return {
            'status': 'Submitted',
            'class': 'bg-primary',
            'code': 'SB'
        }

    return {
        'status': 'Marketing Started',
        'class': 'bg-grey',
        'code': 'MPOL'
    }
