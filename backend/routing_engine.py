"""University Support Directory (12 Demonstration Departments), Intelligent Routing Engine,
and Waiting-Time Bridge for UniGuide AI.

Note: Service metadata, appointment availability, waiting times, and interim resources are
clearly labelled demonstration data for a fictional university environment.
Routing weights are configurable prototype assumptions, not validated clinical/scientific values.
"""

from __future__ import annotations

from typing import Dict, List, Optional

# Configurable prototype weights (must sum to 1.0)
DEFAULT_ROUTING_WEIGHTS: Dict[str, float] = {
    "relevance": 0.50,
    "availability": 0.25,
    "preference": 0.15,
    "accessibility": 0.10,
}

LONG_WAIT_THRESHOLD_DAYS = 7

# 12 University Support Departments (Demonstration Directory)
UNIVERSITY_DEPARTMENTS: List[Dict] = [
    {
        "department_id": "academic-advising",
        "department_name": "Academic Advising",
        "council_head": "Prof. Arvind Kulkarni (Demo)",
        "default_venue": "Academic Block B, Room 104 (Demo)",
        "default_specialist": "Priya Menon, Senior Academic Advisor (Demo)",
        "is_demonstration": True,
        "description": (
            "Course planning, exam accommodation guidance, degree progression, faculty liaison, "
            "and academic recovery plans."
        ),
        "supported_needs": ["Academic Support"],
        "secondary_needs": ["Administrative and Campus Support"],
        "eligibility_requirements": ["All enrolled undergraduate and postgraduate students"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 09:00-17:00 (Demo Hours)",
        "appointment_availability": "Next slot in 3 days",
        "availability_score": 0.78,
        "estimated_waiting_days": 3,
        "estimated_waiting_label": "3 working days (Demo)",
        "communication_methods": ["In-person", "Video Call", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Extended Appointment Time",
            "Screen-Reader Portal",
            "Quiet Sensory Room",
        ],
        "interim_resources": [
            {
                "title": "Academic Study-Skills & Exam Triage Checklist (Demo Resource)",
                "type": "Self-Guided Toolkit",
                "description": "Structured template to prepare course priorities and extension requests before advising.",
                "disclaimer": "Informational guide only; does not replace formal academic advising.",
            }
        ],
        "alternative_human_options": ["Student Mentorship", "Student Administration"],
    },
    {
        "department_id": "student-counselling",
        "department_name": "Student Counselling",
        "council_head": "Dr. Meera Nair (Demo)",
        "default_venue": "Student Wellness Wing, Room 204 (Demo)",
        "default_specialist": "Dr. Kavita Iyer, Campus Counsellor (Demo)",
        "is_demonstration": True,
        "description": (
            "Confidential non-judgmental emotional wellbeing support, stress management, and "
            "short-term psychological counselling."
        ),
        "supported_needs": ["Emotional Wellbeing and Counselling"],
        "secondary_needs": ["Academic Support", "Social Connection and Student Belonging"],
        "eligibility_requirements": ["All currently enrolled students"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 08:30-18:00 (Demo Hours)",
        "appointment_availability": "Limited — next full intake in ~21 days",
        "availability_score": 0.20,
        "estimated_waiting_days": 21,
        "estimated_waiting_label": "~3 weeks / 21 days (Demo)",
        "communication_methods": ["In-person", "Video Call", "Phone"],
        "accessibility_options": [
            "Wheelchair Access",
            "Quiet Sensory Room",
            "Extended Appointment Time",
            "Captioning / Interpreter on Request",
        ],
        "interim_resources": [
            {
                "title": "Grounding & Exam-Stress Decompression Guide (Demo Resource)",
                "type": "Interim Wellbeing Module",
                "description": "Evidence-informed breathing and sleep-hygiene steps while awaiting your intake session.",
                "disclaimer": "Not a substitute for professional counselling or medical care.",
            },
            {
                "title": "Same-Week Drop-In Wellbeing Listening Desk (Demo Resource)",
                "type": "Interim Human Check-in",
                "description": "Brief 15-minute non-clinical check-in with a trained Student Welfare coordinator.",
                "disclaimer": "Interim support while retaining your priority Student Counselling referral.",
            },
        ],
        "alternative_human_options": ["Student Welfare", "Student Health Services", "Student Mentorship"],
    },
    {
        "department_id": "financial-aid",
        "department_name": "Financial Aid",
        "council_head": "Rajeshwar Verma (Demo)",
        "default_venue": "Admin Annex, Bursar Desk 2 (Demo)",
        "default_specialist": "Neha Deshmukh, Financial Aid Officer (Demo)",
        "is_demonstration": True,
        "description": (
            "Tuition installment plans, emergency hardship bursaries, scholarship eligibility reviews, "
            "and student loan guidance."
        ),
        "supported_needs": ["Financial Assistance"],
        "secondary_needs": ["Administrative and Campus Support"],
        "eligibility_requirements": ["Enrolled students or incoming admitted students with fee holds"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 09:00-16:30 (Demo Hours)",
        "appointment_availability": "Next slot in 2 days",
        "availability_score": 0.85,
        "estimated_waiting_days": 2,
        "estimated_waiting_label": "2 working days (Demo)",
        "communication_methods": ["In-person", "Video Call", "Phone", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Screen-Reader Portal",
            "Captioning / Interpreter on Request",
        ],
        "interim_resources": [
            {
                "title": "Tuition Installment & Hardship Grant Document Checklist (Demo Resource)",
                "type": "Preparation Guide",
                "description": "List of documents to gather so your fee-extension review finishes in one appointment.",
                "disclaimer": "Informational checklist only; financial decisions are made by Financial Aid officers.",
            }
        ],
        "alternative_human_options": ["Student Welfare", "Student Administration"],
    },
    {
        "department_id": "career-services",
        "department_name": "Career Services",
        "council_head": "Sanjay Kapoor (Demo)",
        "default_venue": "Placement Centre, Suite 302 (Demo)",
        "default_specialist": "Ananya Bose, Career Advisor (Demo)",
        "is_demonstration": True,
        "description": (
            "Internship navigation, CV/portfolio reviews, career transition workshops, interview prep, "
            "and employer placement guidance."
        ),
        "supported_needs": ["Career and Placement Support"],
        "secondary_needs": ["Academic Support"],
        "eligibility_requirements": ["Enrolled students and recent graduates within 12 months"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 09:30-17:30 (Demo Hours)",
        "appointment_availability": "Next slot in 4 days",
        "availability_score": 0.75,
        "estimated_waiting_days": 4,
        "estimated_waiting_label": "4 working days (Demo)",
        "communication_methods": ["Video Call", "In-person", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Screen-Reader Portal",
            "Captioning / Interpreter on Request",
        ],
        "interim_resources": [
            {
                "title": "Internship Readiness & Career Clarity Workbook (Demo Resource)",
                "type": "Self-Guided Toolkit",
                "description": "Step-by-step reflection prompts to map skills, target roles, and internship timelines.",
                "disclaimer": "Self-directed career aid; pair with a 1-on-1 Career Advisor review.",
            }
        ],
        "alternative_human_options": ["Student Mentorship", "Academic Advising"],
    },
    {
        "department_id": "accommodation-services",
        "department_name": "Accommodation Services",
        "council_head": "Vikramaditya Rao (Demo)",
        "default_venue": "Residential Life Office, Ground Floor (Demo)",
        "default_specialist": "Suresh Pillai, Housing Coordinator (Demo)",
        "is_demonstration": True,
        "description": (
            "On-campus hostel allocation, room transfer requests, maintenance escalations, roommate "
            "mediation, and off-campus lease guidance."
        ),
        "supported_needs": ["Accommodation and Housing"],
        "secondary_needs": ["Administrative and Campus Support", "Financial Assistance"],
        "eligibility_requirements": ["University hostel residents or students seeking verified housing"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Sat, 09:00-17:00 (Demo Hours)",
        "appointment_availability": "Next slot in 2 days",
        "availability_score": 0.84,
        "estimated_waiting_days": 2,
        "estimated_waiting_label": "2 working days (Demo)",
        "communication_methods": ["In-person", "Phone", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Screen-Reader Portal",
            "Extended Appointment Time",
        ],
        "interim_resources": [
            {
                "title": "Hostel & Off-Campus Tenancy Rights Summary (Demo Resource)",
                "type": "Guidance Sheet",
                "description": "How to log urgent facility repairs, deposit queries, and mediation requests.",
                "disclaimer": "Informational overview; not formal legal representation.",
            }
        ],
        "alternative_human_options": ["Student Welfare", "Student Administration"],
    },
    {
        "department_id": "accessibility-services",
        "department_name": "Accessibility Services",
        "council_head": "Dr. Shalini Sen (Demo)",
        "default_venue": "Inclusive Learning Hub, Room 112 (Demo)",
        "default_specialist": "Rohan Chatterjee, Accessibility Specialist (Demo)",
        "is_demonstration": True,
        "description": (
            "Reasonable academic adjustments, assistive technology, accessible exam arrangements, "
            "mobility accommodations, and sensory-friendly support."
        ),
        "supported_needs": ["Accessibility and Disability Support"],
        "secondary_needs": ["Academic Support", "Accommodation and Housing", "Administrative and Campus Support"],
        "eligibility_requirements": ["Students requesting disability, neurodiversity, or accessibility accommodations"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 09:00-17:00 (Demo Hours)",
        "appointment_availability": "Next slot in 3 days",
        "availability_score": 0.80,
        "estimated_waiting_days": 3,
        "estimated_waiting_label": "3 working days (Demo)",
        "communication_methods": ["In-person", "Video Call", "Phone", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Screen-Reader Portal",
            "Quiet Sensory Room",
            "Extended Appointment Time",
            "Captioning / Interpreter on Request",
        ],
        "interim_resources": [
            {
                "title": "Classroom & Exam Adjustment Request Guide (Demo Resource)",
                "type": "Preparation Guide",
                "description": "Overview of temporary adjustments available while formal documentation is reviewed.",
                "disclaimer": "Informational guide; final accommodations are coordinated with faculty.",
            }
        ],
        "alternative_human_options": ["Academic Advising", "Student Welfare"],
    },
    {
        "department_id": "student-administration",
        "department_name": "Student Administration",
        "council_head": "Deepak Malhotra (Demo)",
        "default_venue": "Central Registry Hall, Counter 4 (Demo)",
        "default_specialist": "Pooja Joshi, Registry Coordinator (Demo)",
        "is_demonstration": True,
        "description": (
            "Transcripts, enrolment verification, campus IT/WiFi & portal escalations, classroom "
            "facilities, ID cards, and exam scheduling administration."
        ),
        "supported_needs": ["Administrative and Campus Support"],
        "secondary_needs": ["Academic Support", "Financial Assistance"],
        "eligibility_requirements": ["All enrolled students and incoming registrants"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 09:00-17:00 (Demo Hours)",
        "appointment_availability": "Next slot in 1 day",
        "availability_score": 0.92,
        "estimated_waiting_days": 1,
        "estimated_waiting_label": "1 working day (Demo)",
        "communication_methods": ["In-person", "Email/Portal", "Phone"],
        "accessibility_options": ["Wheelchair Access", "Screen-Reader Portal"],
        "interim_resources": [
            {
                "title": "Campus Self-Service Forms & IT Status Hub (Demo Resource)",
                "type": "Service Directory",
                "description": "Quick links for certificate requests, timetable clashes, and WiFi/portal tickets.",
                "disclaimer": "Demo portal link placeholder.",
            }
        ],
        "alternative_human_options": ["Academic Advising", "Student Welfare"],
    },
    {
        "department_id": "student-welfare",
        "department_name": "Student Welfare",
        "council_head": "Dr. Sunita Bansal (Demo)",
        "default_venue": "Student Union Building, Welfare Suite 101 (Demo)",
        "default_specialist": "Karan Mehta, Student Welfare Officer (Demo)",
        "is_demonstration": True,
        "description": (
            "Holistic student advocacy, same-week welfare triage, emergency hardship coordination, "
            "and multi-department case navigation."
        ),
        "supported_needs": [
            "Emotional Wellbeing and Counselling",
            "Financial Assistance",
            "Accommodation and Housing",
            "Administrative and Campus Support",
        ],
        "secondary_needs": ["Academic Support", "Social Connection and Student Belonging"],
        "eligibility_requirements": ["All enrolled students"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Fri, 08:30-18:00 (Demo Hours)",
        "appointment_availability": "Same-day / next-day triage",
        "availability_score": 0.95,
        "estimated_waiting_days": 1,
        "estimated_waiting_label": "1 working day (Demo)",
        "communication_methods": ["In-person", "Video Call", "Phone"],
        "accessibility_options": [
            "Wheelchair Access",
            "Quiet Sensory Room",
            "Extended Appointment Time",
            "Captioning / Interpreter on Request",
        ],
        "interim_resources": [
            {
                "title": "Cross-Department Case Navigation Summary (Demo Resource)",
                "type": "Navigation Brief",
                "description": "Coordinated plan when your concern spans fees, housing, and wellbeing at once.",
                "disclaimer": "Demonstration support guide; welfare officers coordinate human follow-up.",
            }
        ],
        "alternative_human_options": ["Student Counselling", "Student Health Services"],
    },
    {
        "department_id": "international-student-support",
        "department_name": "International Student Support",
        "council_head": "Elena Fernandez (Demo)",
        "default_venue": "Global Engagement Centre, Room 210 (Demo)",
        "default_specialist": "Tariq Ahmed, International Advisor (Demo)",
        "is_demonstration": True,
        "description": (
            "Visa compliance guidance, cultural transition, international fee & insurance queries, "
            "and arrival housing orientation."
        ),
        "supported_needs": ["Administrative and Campus Support", "Accommodation and Housing", "Financial Assistance"],
        "secondary_needs": ["Social Connection and Student Belonging", "Career and Placement Support"],
        "eligibility_requirements": ["International or exchange students"],
        "eligible_student_types": ["international"],
        "opening_hours": "Mon-Fri, 09:00-17:00 (Demo Hours)",
        "appointment_availability": "Next slot in 2 days",
        "availability_score": 0.86,
        "estimated_waiting_days": 2,
        "estimated_waiting_label": "2 working days (Demo)",
        "communication_methods": ["Video Call", "In-person", "Email/Portal"],
        "accessibility_options": [
            "Wheelchair Access",
            "Captioning / Interpreter on Request",
            "Screen-Reader Portal",
        ],
        "interim_resources": [
            {
                "title": "International Arrival & Compliance FAQ (Demo Resource)",
                "type": "Guidance Sheet",
                "description": "Key steps for enrolment letters, local banking, and accommodation onboarding.",
                "disclaimer": "Informational summary only; not formal immigration legal advice.",
            }
        ],
        "alternative_human_options": ["Student Administration", "Student Community Support"],
    },
    {
        "department_id": "student-mentorship",
        "department_name": "Student Mentorship",
        "council_head": "Prof. Harishankar Iyer (Demo)",
        "default_venue": "Learning Commons, Peer Pod 3 (Demo)",
        "default_specialist": "Aarav Khanna, Lead Peer Mentor (Demo)",
        "is_demonstration": True,
        "description": (
            "Trained senior peer mentors offering study strategy support, campus orientation, "
            "career reflection, and supportive accountability."
        ),
        "supported_needs": ["Academic Support", "Career and Placement Support", "Social Connection and Student Belonging"],
        "secondary_needs": ["Emotional Wellbeing and Counselling"],
        "eligibility_requirements": ["All undergraduate and taught postgraduate students"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Sat, 10:00-19:00 (Demo Hours)",
        "appointment_availability": "Next slot in 2 days",
        "availability_score": 0.88,
        "estimated_waiting_days": 2,
        "estimated_waiting_label": "2 working days (Demo)",
        "communication_methods": ["In-person", "Video Call", "Email/Portal"],
        "accessibility_options": ["Wheelchair Access", "Extended Appointment Time", "Quiet Sensory Room"],
        "interim_resources": [
            {
                "title": "Peer Study Accountability Pairing Guide (Demo Resource)",
                "type": "Peer Resource",
                "description": "Connect with a trained peer mentor for weekly check-ins while awaiting specialist slots.",
                "disclaimer": "Peer mentors provide non-clinical academic and social support only.",
            }
        ],
        "alternative_human_options": ["Academic Advising", "Student Community Support"],
    },
    {
        "department_id": "student-health-services",
        "department_name": "Student Health Services",
        "council_head": "Dr. Nandini Mukherjee (Demo)",
        "default_venue": "Campus Health Clinic, Triage Bay 1 (Demo)",
        "default_specialist": "Nurse Ritika Das, Primary Triage (Demo)",
        "is_demonstration": True,
        "description": (
            "Campus primary health clinic, sleep/fatigue consultations, medical documentation for "
            "exam extensions, and clinical care referrals."
        ),
        "supported_needs": ["Emotional Wellbeing and Counselling", "Accessibility and Disability Support"],
        "secondary_needs": ["Academic Support"],
        "eligibility_requirements": ["All enrolled students with campus registration"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Sat, 08:00-20:00 (Demo Hours)",
        "appointment_availability": "Nurse triage within 2 days; GP ~10 days",
        "availability_score": 0.45,
        "estimated_waiting_days": 10,
        "estimated_waiting_label": "~10 days for routine GP; 2-day nurse triage (Demo)",
        "communication_methods": ["In-person", "Phone", "Video Call"],
        "accessibility_options": [
            "Wheelchair Access",
            "Quiet Sensory Room",
            "Captioning / Interpreter on Request",
            "Extended Appointment Time",
        ],
        "interim_resources": [
            {
                "title": "Campus Nurse Triage & Medical Certificate Workflow (Demo Resource)",
                "type": "Interim Triage Info",
                "description": "Same-week nurse consultation option if you need timely medical review or exam documentation.",
                "disclaimer": "UniGuide AI provides navigation only and never diagnoses medical conditions.",
            }
        ],
        "alternative_human_options": ["Student Welfare", "Student Counselling"],
    },
    {
        "department_id": "student-community-support",
        "department_name": "Student Community Support",
        "council_head": "Maya Krishnan (Demo)",
        "default_venue": "Campus Activity Lounge, Hall A (Demo)",
        "default_specialist": "Devika Sharma, Community Coordinator (Demo)",
        "is_demonstration": True,
        "description": (
            "Student clubs, peer belonging circles, cultural societies, first-year transition groups, "
            "and anti-isolation community activities."
        ),
        "supported_needs": ["Social Connection and Student Belonging"],
        "secondary_needs": ["Emotional Wellbeing and Counselling", "Career and Placement Support"],
        "eligibility_requirements": ["All enrolled students"],
        "eligible_student_types": ["all", "undergraduate", "postgraduate", "international", "hostel_resident"],
        "opening_hours": "Mon-Sun, 10:00-20:00 (Demo Hours)",
        "appointment_availability": "Next drop-in circle in 1 day",
        "availability_score": 0.94,
        "estimated_waiting_days": 1,
        "estimated_waiting_label": "1 day / open drop-in circles (Demo)",
        "communication_methods": ["In-person", "Video Call", "Email/Portal"],
        "accessibility_options": ["Wheelchair Access", "Quiet Sensory Room", "Screen-Reader Portal"],
        "interim_resources": [
            {
                "title": "Low-Pressure Campus Interest Circles Schedule (Demo Resource)",
                "type": "Community Calendar",
                "description": "Small-group study cafés and peer welcome meetups open throughout the week.",
                "disclaimer": "Social belonging option; not a replacement for professional counselling.",
            }
        ],
        "alternative_human_options": ["Student Mentorship", "Student Welfare"],
    },
]

DEPT_BY_ID: Dict[str, Dict] = {d["department_id"]: d for d in UNIVERSITY_DEPARTMENTS}
DEPT_BY_NAME: Dict[str, Dict] = {d["department_name"]: d for d in UNIVERSITY_DEPARTMENTS}


def get_all_services() -> List[Dict]:
    return UNIVERSITY_DEPARTMENTS


def _normalize_weights(weights: Optional[Dict[str, float]] = None) -> Dict[str, float]:
    w = dict(DEFAULT_ROUTING_WEIGHTS)
    if weights:
        w.update({k: float(v) for k, v in weights.items() if k in w and v >= 0})
    total = sum(w.values())
    if total <= 0:
        return dict(DEFAULT_ROUTING_WEIGHTS)
    return {k: v / total for k, v in w.items()}


def recommend_departments(
    needs: List[str],
    need_weights: Optional[Dict[str, float]] = None,
    student_type: str = "all",
    preferred_channel: str = "Video Call",
    accessibility_requirements: Optional[List[str]] = None,
    mandatory_accessibility: bool = False,
    routing_weights: Optional[Dict[str, float]] = None,
    top_k: int = 5,
) -> Dict:
    """Filter eligible departments and rank them with configurable weighted scoring.

    Safety rule: Never recommend an inappropriate department (relevance == 0) merely because
    it has a shorter waiting time.
    """
    selected_needs = list(dict.fromkeys([n for n in needs if n]))
    acc_reqs = [a for a in (accessibility_requirements or []) if a and a != "None"]
    weights = _normalize_weights(routing_weights)

    # If the student selected accessibility requirements, ensure Accessibility Services is considered relevant
    effective_needs = list(selected_needs)
    if acc_reqs and "Accessibility and Disability Support" not in effective_needs:
        # Boost accessibility support without discarding primary needs
        pass

    scored: List[Dict] = []
    filtered_out: List[Dict] = []

    for dept in UNIVERSITY_DEPARTMENTS:
        # 1. Eligibility check
        if student_type != "all" and student_type not in dept["eligible_student_types"]:
            filtered_out.append(
                {
                    "department_id": dept["department_id"],
                    "department_name": dept["department_name"],
                    "reason": f"Eligibility constrained to {', '.join(dept['eligible_student_types'])}",
                }
            )
            continue

        # 2. Support relevance check (never recommend irrelevant service for short wait!)
        primary_hits = [n for n in effective_needs if n in dept["supported_needs"]]
        secondary_hits = [n for n in effective_needs if n in dept.get("secondary_needs", [])]
        acc_bonus_hit = bool(acc_reqs and "Accessibility and Disability Support" in dept["supported_needs"])

        if not primary_hits and not secondary_hits and not acc_bonus_hit:
            continue

        # Compute normalized relevance score in [0, 1]
        if need_weights:
            denom = max(sum(need_weights.get(n, 0.5) for n in effective_needs), 1e-6)
            raw_rel = (
                sum(need_weights.get(n, 0.7) for n in primary_hits)
                + 0.45 * sum(need_weights.get(n, 0.5) for n in secondary_hits)
            ) / denom
        else:
            denom = max(len(effective_needs), 1)
            raw_rel = (len(primary_hits) + 0.45 * len(secondary_hits)) / denom

        if acc_bonus_hit and raw_rel == 0:
            raw_rel = 0.65
        relevance_score = min(1.0, max(0.0, raw_rel))

        # Guardrail: minimum relevance floor so peripheral secondary matches never outrank primary care
        if not primary_hits and not acc_bonus_hit and relevance_score < 0.35:
            continue

        # 3. Mandatory accessibility filter
        dept_acc = set(dept["accessibility_options"])
        if acc_reqs:
            matched_acc = [r for r in acc_reqs if r in dept_acc]
            acc_match_score = len(matched_acc) / len(acc_reqs)
            if mandatory_accessibility and acc_match_score < 1.0:
                filtered_out.append(
                    {
                        "department_id": dept["department_id"],
                        "department_name": dept["department_name"],
                        "reason": f"Missing required accessibility option(s): {', '.join(set(acc_reqs) - dept_acc)}",
                    }
                )
                continue
        else:
            matched_acc = []
            acc_match_score = 1.0

        # 4. Preference match (communication channel)
        pref_match_score = 1.0 if preferred_channel in dept["communication_methods"] else 0.35

        # 5. Availability score
        avail_score = float(dept["availability_score"])

        # Weighted score
        routing_score = (
            weights["relevance"] * relevance_score
            + weights["availability"] * avail_score
            + weights["preference"] * pref_match_score
            + weights["accessibility"] * acc_match_score
        )

        # Waiting-Time Bridge check
        long_wait = dept["estimated_waiting_days"] > LONG_WAIT_THRESHOLD_DAYS
        bridge = None
        if long_wait:
            alt_depts = [
                {
                    "department_id": DEPT_BY_NAME[name]["department_id"],
                    "department_name": name,
                    "estimated_waiting_label": DEPT_BY_NAME[name]["estimated_waiting_label"],
                    "description": DEPT_BY_NAME[name]["description"],
                }
                for name in dept.get("alternative_human_options", [])
                if name in DEPT_BY_NAME
            ]
            bridge = {
                "triggered": True,
                "estimated_waiting_days": dept["estimated_waiting_days"],
                "estimated_waiting_label": dept["estimated_waiting_label"],
                "message": (
                    f"{dept['department_name']} currently has an estimated wait of {dept['estimated_waiting_label']}. "
                    "You can submit and retain your primary referral while using interim resources or connecting "
                    "with an alternative human support option below."
                ),
                "retains_original_referral": True,
                "interim_resources": dept.get("interim_resources", []),
                "alternative_human_options": alt_depts,
                "disclaimer": (
                    "Interim resources and peer check-ins help bridge waiting times and do NOT replace "
                    "professional counselling, clinical, or specialist care."
                ),
            }

        reasons = []
        if primary_hits:
            reasons.append(f"Directly addresses {', '.join(primary_hits)}")
        elif secondary_hits:
            reasons.append(f"Provides cross-functional support for {', '.join(secondary_hits)}")
        if acc_bonus_hit:
            reasons.append("Specializes in requested accessibility accommodations")
        if preferred_channel in dept["communication_methods"]:
            reasons.append(f"Supports your preferred {preferred_channel} channel")
        if matched_acc:
            reasons.append(f"Offers {', '.join(matched_acc)}")

        scored.append(
            {
                "department_id": dept["department_id"],
                "department_name": dept["department_name"],
                "description": dept["description"],
                "supported_needs": dept["supported_needs"],
                "matched_needs": primary_hits or secondary_hits,
                "eligibility_requirements": dept["eligibility_requirements"],
                "opening_hours": dept["opening_hours"],
                "appointment_availability": dept["appointment_availability"],
                "estimated_waiting_days": dept["estimated_waiting_days"],
                "estimated_waiting_label": dept["estimated_waiting_label"],
                "communication_methods": dept["communication_methods"],
                "accessibility_options": dept["accessibility_options"],
                "routing_score": round(routing_score, 4),
                "score_breakdown": {
                    "relevance": round(relevance_score, 3),
                    "availability": round(avail_score, 3),
                    "preference_match": round(pref_match_score, 3),
                    "accessibility_match": round(acc_match_score, 3),
                },
                "relevance_explanation": " • ".join(reasons),
                "waiting_time_bridge": bridge,
                "is_demonstration": True,
            }
        )

    scored.sort(key=lambda x: (-x["routing_score"], x["estimated_waiting_days"]))

    return {
        "recommendations": scored[:top_k],
        "all_eligible_count": len(scored),
        "filtered_out": filtered_out,
        "weights_used": weights,
        "weights_note": (
            "Routing weights are configurable prototype assumptions (0.50 relevance, 0.25 availability, "
            "0.15 preference, 0.10 accessibility) and not validated clinical values."
        ),
    }
