def calculate_score(lead):
    score = 0

    if lead.get("website"):
        score += 25

    if lead.get("email"):
        score += 25

    rating = lead.get("rating", 0)

    if rating < 3.8:
        score += 30
    else:
        score += 15

    if not lead.get("website"):
        score += 20

    return min(score, 100)


def detect_opportunity(lead):
    if not lead.get("website"):
        return "Business has no website. Good opportunity for website development."

    if lead.get("rating", 0) < 3.8:
        return "Low rating detected. Good opportunity for reputation management or marketing."

    return "Business looks active. Good opportunity for digital marketing outreach."


def generate_message(lead):
    return f"""
Hi {lead.get('business_name')},

I noticed your business in {lead.get('location')}. 
I help businesses improve their online presence through websites, automation, and lead generation systems.

I found this opportunity: {lead.get('opportunity')}

Would you be open to a quick discussion?

Thanks.
"""