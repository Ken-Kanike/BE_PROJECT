"""
02_generate_rag_docs.py
=======================
Generates the railway policy/FAQ documents for the RAG vector database.
These are written from scratch based on official Indian Railways policies.

NO DOWNLOAD NEEDED — all text is generated here.

Outputs (in datasets/rag_docs/):
  cancellation_policy.txt
  tatkal_policy.txt
  refund_policy.txt
  booking_faqs.txt
  pnr_guide.txt
  seat_classes_guide.txt
  quota_guide.txt
  chart_preparation.txt
  platform_boarding.txt
  special_trains.txt

Run: python data_pipeline/02_generate_rag_docs.py
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
OUT_DIR    = os.path.join(SLM_ROOT, "datasets", "rag_docs")
os.makedirs(OUT_DIR, exist_ok=True)

# ─── Document content dictionary ─────────────────────────────
DOCS = {}

# ─────────────────────────────────────────────────────────────
DOCS["cancellation_policy.txt"] = """
INDIAN RAILWAYS TICKET CANCELLATION POLICY

1. CANCELLATION RULES — GENERAL (CONFIRMED TICKETS)

1a. Cancellation Charges by Time Before Departure:
- More than 48 hours before departure:
  - AC First Class (1A): ₹240 flat charge
  - AC 2-Tier (2A): ₹200 flat charge
  - AC 3-Tier (3A) / AC Chair Car (CC) / AC 3-Economy (3E): ₹180 flat charge
  - Sleeper Class (SL): ₹120 flat charge
  - Second Class (2S): ₹60 flat charge

- Between 12 and 48 hours before departure:
  - 25% of total fare, subject to minimum flat rates above

- Between 4 hours and 12 hours before departure:
  - 50% of total fare, subject to minimum flat rates above

- Less than 4 hours before departure or after departure time up to 2 hours:
  - No refund. Ticket is non-refundable.

- If train is more than 3 hours late and passenger does not want to travel:
  - Full refund can be claimed by surrendering ticket at station within the same day.

2. CANCELLATION — RAC TICKETS
- If RAC ticket cancelled more than 30 minutes before departure: refund after deducting ₹60 for 2S, ₹120 for SL, ₹180 for AC classes.
- If cancelled less than 30 minutes before or after departure: no refund.

3. CANCELLATION — WAITLIST TICKETS
- If waitlisted ticket is cancelled before chart preparation: full refund minus clerkage charge of ₹20–30.
- If waitlisted ticket is still on WL after chart preparation: auto-refund within 5–7 days. No manual cancellation needed.
- If WL ticket cancelled after chart preparation: no refund.

4. ONLINE CANCELLATION (IRCTC)
- Tickets booked online can be cancelled at irctc.co.in up to 30 minutes before departure.
- Refund is credited to original payment method within 5–7 banking days.

5. COUNTER CANCELLATION
- Tickets can be cancelled at any PRS counter.
- Counter cancellation allowed up to 30 minutes before departure for confirmed tickets.
- After chart preparation: only at station of boarding with TDR filing.

6. TATKAL TICKETS — NO REFUND
- Tatkal tickets are generally non-refundable except in cases of train cancellation or route diversion by Railways.
- If train is cancelled by Railways: full refund including Tatkal charges.

7. TDR (Ticket Deposit Receipt)
- File TDR online at IRCTC for special cases: train late by 3+ hours, passenger not allowed to board, etc.
- TDR must be filed within 72 hours of scheduled departure.
- Refund process takes 60–90 days after TDR approval.

8. PARTIAL CANCELLATION
- For group bookings, individual passengers in a PNR can be cancelled.
- Charges apply per cancelled passenger.

9. SEASON TICKET CANCELLATION
- Monthly passes and quarterly passes can be cancelled.
- Refund proportional to unused days minus ₹30 processing fee.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["tatkal_policy.txt"] = """
INDIAN RAILWAYS TATKAL BOOKING POLICY

1. WHAT IS TATKAL?
Tatkal is an emergency booking quota that opens one day before the date of journey.
It allows passengers to book confirmed tickets at a premium (Tatkal charge) even when general quota is full.

2. BOOKING WINDOW
- Tatkal booking opens at 10:00 AM for AC classes (1A, 2A, 3A, CC, EC)
- Tatkal booking opens at 11:00 AM for non-AC classes (SL, 2S)
- Booking opens exactly one day (D-1) before the journey date (excluding the journey date itself)
- Example: For a train on 15th October, Tatkal opens on 14th October at 10:00 AM (for AC)

3. TATKAL CHARGES (per passenger)
These are charged OVER AND ABOVE the normal fare:
- AC First Class (1A): ₹400 minimum, 30% of basic fare maximum
- AC 2-Tier (2A): ₹300 minimum, 30% of basic fare maximum
- AC 3-Tier (3A): ₹300 minimum, 30% of basic fare maximum
- AC Chair Car (CC): ₹125 minimum, 30% of basic fare maximum
- Sleeper Class (SL): ₹100 minimum, 30% of basic fare maximum
- Second Sitting (2S): ₹10 minimum, 30% of basic fare maximum

4. TATKAL REFUND RULES
- Tatkal tickets are GENERALLY NON-REFUNDABLE.
- Exception 1: If train is cancelled by Railways → full refund including Tatkal charges.
- Exception 2: If train is late by more than 3 hours and passenger decides not to travel → refund of fare only (not Tatkal charges).
- Exception 3: Route change by Railways that doesn't serve the boarding station.
- NO REFUND if passenger cancels voluntarily, even before departure.

5. TATKAL QUOTA ALLOCATION
- Tatkal quota is typically 10–30% of total coach capacity.
- Separate Tatkal quota for each class.
- Once Tatkal quota exhausts: no more Tatkal tickets available for that train-date.

6. ID PROOF REQUIREMENT
- One passenger per PNR must carry valid photo ID on the train.
- Accepted IDs: Aadhaar, Passport, Voter ID, Driving License, PAN Card, Photo ID card issued by employer (Government).
- ID number must be entered at time of booking.

7. PREMIUM TATKAL
- Some trains offer Premium Tatkal where fare is dynamic (auction-based).
- Premium Tatkal can be significantly more expensive.
- No waiting list in Premium Tatkal — only confirmed or nothing.

8. IMPORTANT RESTRICTIONS
- Maximum 2 passengers per PNR for Tatkal bookings on IRCTC during the first 30 minutes of opening.
- IRCTC master list is blocked during Tatkal window to prevent agent abuse.
- Agent booking: Tatkal bookings restricted for agents from 10:00 to 10:30 AM (for AC) and 11:00 to 11:30 AM (for SL).
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["seat_classes_guide.txt"] = """
INDIAN RAILWAYS SEAT CLASSES — COMPLETE GUIDE

1. FIRST AC (1A) — Highest Class
- 4-berth or 2-berth lockable cabins (Coupe)
- Fully air-conditioned with temperature control
- Bedroll provided
- Maximum privacy
- Most expensive class
- Berth types: Lower (L), Upper (U) — Coupe: Lower (CL), Upper (CU)

2. SECOND AC (2A)
- 4-berth open bays (2 lower + 2 upper per bay)
- Side berths also present (side lower + side upper)
- Air-conditioned
- Bedroll provided
- Curtains for privacy

3. THIRD AC (3A)
- 6-berth open bays (2 lower + 2 middle + 2 upper per bay)
- Side berths (side lower + side upper)
- Air-conditioned
- Bedroll provided
- No curtains for individual bays

4. THIRD AC ECONOMY (3E)
- Similar to 3A but with a modified bay configuration
- More passengers per coach
- Air-conditioned
- Lower fare than 3A

5. CHAIR CAR (CC)
- Day trains / Shatabdi / Vande Bharat only
- Airline-style seats (not berths)
- Air-conditioned
- No berths — only seats

6. EXECUTIVE CLASS (EC)
- Premium chair car for Shatabdi Express
- Wider seats with more legroom
- Air-conditioned
- Catering sometimes included

7. SLEEPER CLASS (SL)
- 6-berth bays (same layout as 3A)
- NOT air-conditioned
- No bedroll (bring your own blanket)
- Most popular class for budget travel
- Berths: Lower, Middle, Upper, Side Lower, Side Upper

8. SECOND SITTING (2S)
- Non-AC sitting coaches
- Cheapest class
- Mostly for short distances or DEMU/MEMU trains
- No berths — only seats

BERTH PREFERENCE GUIDE:
- Lower berth: Easiest access, good for elderly/disabled, but least private in SL/3A
- Middle berth: Only for sleeping (can't be used during day). Most unused by preference.
- Upper berth: Most privacy, good for sleeping but difficult to climb for elderly.
- Side Lower: Slightly cramped, faces passageway. Good for solo travelers.
- Side Upper: Most private, best for sleeping. No sharing with others.

BOOKING PREFERENCE: Lower > Side Lower > Upper > Side Upper > Middle (general preference order)
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["quota_guide.txt"] = """
INDIAN RAILWAYS BOOKING QUOTAS — COMPLETE GUIDE

WHAT IS A QUOTA?
Railways divides each coach into different pools (quotas) for different categories of passengers.
When booking, you select a quota. The most common is General (GN).

1. GENERAL QUOTA (GN)
- Available to all passengers
- Open for booking 60 days in advance (D-60)
- Most seats fall under this quota

2. TATKAL QUOTA (TQ)
- Emergency quota — opens D-1 (one day before journey) at 10:00 AM (AC) / 11:00 AM (SL)
- Higher fare than GN
- Generally non-refundable

3. PREMIUM TATKAL (PT)
- Dynamic pricing tatkal
- Fare increases as seats fill up
- No waitlisting

4. LADIES QUOTA (LD)
- Reserved seats/berths for women traveling alone or with children
- Can be booked only if all passengers are female
- Separate quota in each coach

5. LOWER BERTH QUOTA (LB)
- Reserved lower berths for senior citizens (60+), persons with disability, pregnant women
- Auto-allotted based on age entered during booking

6. HANDICAPPED QUOTA (HP)
- Reserved for physically disabled passengers
- Booking through IRCTC PH category or at counter with certificate

7. DEFENCE QUOTA (DF)
- For armed forces personnel
- Requires valid defence ID

8. FOREIGN TOURIST QUOTA (FT)
- For foreign nationals
- Can be booked at PRS counters or International Tourist Bureau (New Delhi/Mumbai)

9. EMERGENCY QUOTA (EQ)
- Released by Railway zone 24 hours before journey
- Can be booked at PRS counter only, not online

10. SPOT BOOKING (SB)
- Available at station (PRS counter) after chart preparation
- Any remaining berths/seats can be booked

WAITLIST STATUS GUIDE:
- GNWL — General Waitlist (has good chance of confirmation)
- RLWL — Remote Location Waitlist (intermediate station quota WL)
- PQWL — Pooled Quota Waitlist (smaller chance of confirmation)
- TQWL — Tatkal Quota Waitlist
- RAC — Reservation Against Cancellation (entitled to travel, share berth with one other RAC passenger)
- Confirm — Seat is confirmed

CONFIRMATION PROBABILITY (approximate):
- GNWL 1–30: High (>80%) especially for popular routes
- GNWL 31–60: Medium (~50%)
- GNWL 61+: Low (<20%)
- RAC: Almost certain to travel (berth may not be guaranteed but seat is)
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["booking_faqs.txt"] = """
INDIAN RAILWAYS BOOKING — FREQUENTLY ASKED QUESTIONS

Q: How many days in advance can I book a train ticket?
A: Tickets can be booked up to 60 days before the journey date (for most trains). Tatkal opens 1 day before.

Q: How many tickets can I book per month on IRCTC?
A: Individual users can book up to 6 tickets per month. With Aadhaar-verified accounts: up to 12 tickets per month.

Q: Can I book tickets for someone else?
A: Yes. You can book tickets for family and friends. The ticket should have the actual passenger name and age.

Q: What is the maximum number of passengers per PNR?
A: 6 passengers per PNR for general bookings.

Q: What is e-ticket vs i-ticket?
A: e-ticket: Print at home or show on mobile. i-ticket: Delivered by post (takes 3-5 days, not instant).

Q: Do I need to carry a printout of my e-ticket?
A: No. You can show the e-ticket on mobile phone (IRCTC Rail Connect app or screenshot). The TTE will scan or note the PNR.

Q: What ID proof is valid on the train?
A: Aadhaar card, Passport, Voter ID, Driving License, PAN Card, Student ID (government institution), Employee Photo ID (government/PSU), Senior Citizen card issued by government.

Q: Can I change my boarding station?
A: Yes, boarding station change is allowed up to 24 hours before departure through IRCTC website. The ticket must be for a station on the route ahead of the new boarding station.

Q: What if I miss my train?
A: A missed train ticket has no value. There is no refund unless the train itself was cancelled/significantly late.

Q: Can I transfer a train ticket to someone else?
A: No. Train tickets are non-transferable. The passenger name on the ticket must match the person traveling.

Q: What is the child fare policy?
A: Children below 5 years: Free (no seat). Children 5-12 years: 50% of adult fare. Children 12+: Full fare.

Q: What is a concession ticket?
A: Indian Railways offers concessions for: Senior Citizens (40% women, 40% men), Students (25-50%), Patients traveling to government hospitals (25-100%), Divyangjan/disabled passengers (25-75% depending on class and disability).

Q: How do I get a duplicate ticket if I lose my e-ticket?
A: For e-tickets: You can reprint from IRCTC website. For counter tickets: Apply at station with FIR copy and Indemnity Bond.

Q: What is Platform Ticket?
A: Platform tickets (₹10–₹50) allow non-passengers to enter the platform to see off or receive travelers. Valid for 2 hours.

Q: What is NTES?
A: National Train Enquiry System — government app/website to check live train running status. Available at enquiry.indianrail.gov.in or NTES app.

Q: Can I request a wheelchair at the station?
A: Yes. Wheelchair facility is available at major stations. Request in advance through IRCTC or by calling the station master. Free of charge.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["pnr_guide.txt"] = """
PNR (PASSENGER NAME RECORD) — COMPLETE GUIDE

WHAT IS PNR?
PNR is a 10-digit unique number assigned to every train ticket booking.
It contains all information about the journey: passenger names, train, dates, class, seat.

PNR NUMBER FORMAT:
- 10 digits
- First digit indicates the zone/region
- Example: 2345678901, 4567890123

HOW TO CHECK PNR STATUS:
1. IRCTC website: irctc.co.in → My Transactions → Booked Ticket History
2. IRCTC Rail Connect app
3. SMS: SMS "PNR <10-digit number>" to 139
4. NTES app: enquiry.indianrail.gov.in
5. Google: Type "PNR status <number>" — shows result directly
6. Third-party apps: RailRadar, Where is my Train, ixigo

UNDERSTANDING PNR STATUS:
- CNF/Confirmed: Seat is confirmed. Coach and berth number assigned.
- RAC XX/YY: Reservation Against Cancellation. XX = RAC number. You'll travel but may share berth.
- WL XX/YY: Waitlisted. XX = current WL position, YY = booking WL position. Need to improve before chart preparation.
- GNWL: General Waitlist
- TQWL: Tatkal Waitlist
- RLWL: Remote Location Waitlist (local quota waitlist)
- Regret/Can WL: No possibility of confirmation. Should cancel for refund.

CHART PREPARATION:
- Chart is prepared 4 hours before train departure (earlier for some trains).
- After chart: WL tickets that didn't confirm are automatically cancelled. Refund is auto-credited.
- After chart: Confirmed ticket holders can see their exact coach and berth number.

PNR FOR CANCELLED TICKETS:
- If ticket is cancelled, PNR becomes invalid.
- Refund is processed to original payment source.
- PNR number should not be shared publicly after cancellation.

CHECKING PNR FOR GROUP BOOKINGS:
- One PNR can have up to 6 passengers.
- All passengers on same PNR will have same coach/compartment (if confirmed).
- Individual passengers can have different berth statuses (e.g., some confirmed, some on WL).

PNR VALIDITY:
- PNR is valid only for the specific train and date mentioned.
- Cannot be used for different date or train.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["chart_preparation.txt"] = """
CHART PREPARATION AND BOARDING PROCESS — INDIAN RAILWAYS

WHAT IS CHART?
The chart is the final passenger list for each coach of a train. It lists all confirmed passengers with their coach and berth numbers.

WHEN IS CHART PREPARED?
- Normally: 4 hours before train departure
- Some trains (especially originating early morning): night before
- Remote trains: up to 8 hours before departure

WHAT HAPPENS WHEN CHART IS PREPARED:
1. All waitlisted tickets are evaluated for confirmation based on cancellations received.
2. Confirmed WL tickets get coach and berth assigned.
3. Remaining WL tickets are automatically cancelled → auto-refund initiated.
4. The physical chart is attached to each coach.
5. No new bookings or cancellations possible after chart except via TTE.

CURRENT STATUS vs BOOKING STATUS:
- Booking status: Status at time of booking (e.g., WL 45)
- Current status: Status after chart preparation (e.g., CNF/B2/32 or STILL WL)

BOARDING THE TRAIN:
- Arrive at station at least 30 minutes before departure.
- Check chart on the coach or on IRCTC app for your coach/berth number.
- Charts are pasted at coach entry doors.
- Show e-ticket (mobile) or printed ticket to TTE.

TRAVELING ON WL/RAC TICKETS AFTER CHART:
- If your ticket is RAC after chart preparation: You MAY board the train. The TTE will arrange accommodation.
- If your ticket is WL after chart preparation: Do NOT board the train. Get a refund.
- Waitlisted passengers who board are considered ticketless and may be fined.

TTE (Travelling Ticket Examiner):
- TTE verifies tickets on the train.
- Can accommodate RAC/WL passengers if berths are available due to no-shows.
- Fine for ticketless travel: Minimum ₹250 or fare + penalty.

SPOT BOOKING AFTER CHART:
- Any berths/seats that remained empty after chart can be spot-booked at the station PRS counter.
- These are sold at normal fare.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["refund_policy.txt"] = """
INDIAN RAILWAYS REFUND POLICY — DETAILED GUIDE

1. AUTOMATIC REFUND SITUATIONS
These cases give automatic full refund without any action from passenger:
- Train cancelled by Railways
- Waitlisted ticket not confirmed after chart preparation (auto-cancelled)
- Train delayed by 3+ hours and passenger decides not to travel (TDR required if e-ticket)
- Partial cancellation of train (not reaching destination): Refund for unserved portion

2. REFUND TIMELINE
- IRCTC online bookings: 5–7 banking days to original payment method
- Counter bookings: Same day at cancellation counter (cash or bank transfer)
- TDR refunds: 60–90 days after TDR approval

3. TDR — TICKET DEPOSIT RECEIPT
Used when:
- Train arrives at destination 3+ hours late
- Passenger was not allowed to board due to Railways fault
- Train diverted away from passenger's route
- Passenger unable to board due to medical emergency (with certificate)

HOW TO FILE TDR:
- Online: IRCTC website → My Transactions → File TDR
- At station: Station master's office
- Deadline: Within 72 hours of actual/scheduled departure

4. NO REFUND CASES
- Tatkal tickets (voluntary cancellation by passenger)
- Tickets cancelled after 4 hours of departure (confirmed tickets)
- WL tickets cancelled after chart preparation
- Lost tickets (no refund without TDR and police complaint)

5. PARTIAL REFUND CASES
- Group ticket partial cancellation: Remaining passengers' ticket remains valid
- Journey upgraded/downgraded: Difference in fare refunded/collected

6. REFUND FOR IRCTC PAYMENT FAILURES
- If payment debited but ticket not booked: Auto-refund within 5–7 days
- Contact IRCTC helpline (0755-6610661) if not refunded

7. RESERVATION CHARGES (NEVER REFUNDED)
- Reservation charge of ₹15–₹40 depending on class is non-refundable even on full cancellation.

8. GST ON REFUNDS
- GST paid on ticket is refunded proportionally when ticket is cancelled.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["special_trains.txt"] = """
SPECIAL TRAINS AND PREMIUM SERVICES — INDIAN RAILWAYS

1. RAJDHANI EXPRESS
- Premium overnight express connecting state capitals to New Delhi
- Fully air-conditioned (1A, 2A, 3A)
- Catering included in ticket price
- Higher fare than regular express trains
- Higher priority on railway network (fast)
- Pantry car with meals throughout journey
- Example: Mumbai Rajdhani (12952), Howrah Rajdhani (12301)

2. SHATABDI EXPRESS
- Premium day train for intercity travel
- Air-conditioned chair car (CC) and executive chair car (EC)
- Catering included
- High speed (up to 130 km/h)
- Returns same day (not overnight)
- Example: New Delhi – Bhopal Shatabdi (12002)

3. DURONTO EXPRESS
- Non-stop or limited-stop long distance train
- AC classes available (1A, 2A, 3A)
- Very limited halts (only technical stops)
- Faster than regular express for same route
- Pantry car included

4. VANDE BHARAT EXPRESS (Train 18)
- Modern semi-high-speed train (up to 160 km/h)
- Fully air-conditioned
- Chair car configuration (CC and EC classes)
- Self-propelled (no separate locomotive)
- Best amenities on Indian Railways currently
- Growing network — now runs on 50+ routes
- Automatic doors, infotainment screens, GPS display

5. HUMSAFAR EXPRESS
- Premium sleeper — all 3AC with upgraded interiors
- Attached pantry car
- GPS-based tracking
- Mobile/laptop charging points

6. ANTYODAYA EXPRESS
- Fully unreserved (2S class only)
- For general/migrant passengers
- No reservation required
- Low cost

7. TEJAS EXPRESS
- Operated by IRCTC (not Indian Railways directly)
- Premium service with on-demand food, entertainment
- Delay compensation policy (if late by 1+ hour)
- AC Chair Car and Executive class

8. SUVIDHA EXPRESS / HOLIDAY SPECIALS
- Run during peak seasons (Diwali, Holi, summer)
- Dynamic pricing (higher fare)
- Extra capacity trains

9. GARIB RATH
- Budget AC train (3AC only, more passengers per coach)
- Lower fare than regular AC trains
- Bedroll on chargeable basis

TRAIN CATEGORIES BY SPEED (APPROX):
- Vande Bharat: Up to 160 km/h
- Rajdhani/Shatabdi/Duronto: 110-130 km/h
- Superfast Express (SF): 55+ km/h average
- Express: 45-55 km/h average
- Passenger/Slow: <45 km/h
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["station_facilities.txt"] = """
RAILWAY STATION FACILITIES — GUIDE FOR PASSENGERS

MAJOR STATION FACILITIES:
1. Waiting Rooms: Available at most stations. AC waiting room at major stations.
2. Retiring Rooms: Short-stay rooms at station (3 to 24 hours). Book at station or online.
3. Cloak Room/Left Luggage: Paid luggage storage. ₹15–₹25 per bag per day.
4. Platform Ticket: Required for non-passengers entering platform. ₹10 to ₹50.
5. Enquiry Counter: For train information, platform numbers. Also call 139.
6. Reservation Counter: For ticket booking, cancellation, TDR.
7. PRS (Passenger Reservation System): Ticketing offices for advance booking.
8. UTS (Unreserved Ticketing System): For unreserved/platform/local tickets.
9. Food: Approved pantry vendors, IRCTC stalls, private restaurants in station.
10. Medical: First aid rooms, hospitals at major junctions.
11. Wheelchairs: Free wheelchair assistance. Request in advance.
12. Porter/Coolie: Licensed porters identified by red shirts and metal arm badge.
13. ATM: Available at most major stations.
14. Prepaid Auto/Taxi: At major stations. Fixed rates, safer than bargaining.
15. Free Wi-Fi: Google/Railtel Wi-Fi at 6,000+ stations.

STATION CATEGORIES:
- NSGA (Non-Suburban Grade A): Major stations (like Mumbai CST, New Delhi, Howrah)
- A1/A/B/C: Graded based on revenue and passenger count
- Halt Station: Smallest stations with minimal facilities

IMPORTANT HELPLINE NUMBERS:
- Railway Enquiry: 139 (24x7)
- Train Complaint: 182 (24x7)
- Medical Emergency: 138
- Security/GRP: 1512
- IRCTC Customer Care: 0755-6610661 / 0755-4090600

LUGGAGE ALLOWANCE (FREE):
- 1A: 70 kg
- 2A: 50 kg
- 3A / CC / FC: 40 kg
- SL / 2S: 40 kg
- Extra luggage charged at parcel rate.
""".strip()

# ─────────────────────────────────────────────────────────────
DOCS["senior_citizen_policy.txt"] = """
SENIOR CITIZEN AND SPECIAL CATEGORY CONCESSIONS — INDIAN RAILWAYS

1. SENIOR CITIZEN CONCESSION
- Male passengers aged 60 and above: 40% concession on basic fare
- Female passengers aged 58 and above: 50% concession on basic fare
- Applicable on all classes except 1AC on Rajdhani/Shatabdi
- Proof required: Age proof (Aadhaar/Passport) shown to TTE on request

HOW TO BOOK WITH CONCESSION:
- During booking, select 'Senior Citizen' under passenger category
- System automatically applies concession

LOWER BERTH PREFERENCE:
- Senior citizens (60+) automatically get lower berth preference
- If lower berth not available, they are accommodated on next available lower/side lower

2. STUDENT CONCESSION
- Students traveling for educational purposes get 25-50% concession
- Must have concession certificate from institution
- Only at PRS counter, not available online

3. DIVYANGJAN (PERSONS WITH DISABILITY) CONCESSION
- Visually impaired: 75% concession (can bring one escort)
- Orthopedically handicapped: 75% on SL, 50% on AC
- Mentally challenged: 50% concession
- Deaf and Dumb: 50% concession
- Escort (if recommended by doctor): Same concession as patient

4. PATIENTS CONCESSION
- Cancer patients: 75% on all classes (with recommendation letter from govt. hospital)
- Heart surgery patients: 50-75%
- Dialysis patients: 75%
- Thalassemia/Hemophilia patients: 50-100%

5. FREEDOM FIGHTERS CONCESSION
- Freedom fighters and their spouses: 100% concession
- Valid on all classes including 1AC

6. TEACHERS (NATIONAL AWARD) CONCESSION
- Teachers with National Award from Government: 50% concession once per year

7. JOURNALISTS CONCESSION
- Accredited journalists with government press card: 40% concession
""".strip()

# ─────────────────────────────────────────────────────────────
# Write all documents
for filename, content in DOCS.items():
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    word_count = len(content.split())
    print(f"  ✅ {filename:<40} ({word_count:,} words)")

print(f"\n✅ Generated {len(DOCS)} RAG documents in {OUT_DIR}")
print(f"Total size: {sum(len(c) for c in DOCS.values()):,} characters")
print("\nNext: Run 03_generate_station_metadata.py")
