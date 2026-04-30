import pandas as pd
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages

from .models import Lead
from .scraper import get_real_leads, extract_email_from_website
from .analyzer import calculate_score, detect_opportunity, generate_message



def dashboard(request):
    query = request.GET.get("q", "")
    score_filter = request.GET.get("score", "")

    leads = Lead.objects.all().order_by("-score", "-created_at")

    if query:
        leads = leads.filter(business_name__icontains=query)

    if score_filter == "high":
        leads = leads.filter(score__gte=70)

    if score_filter == "medium":
        leads = leads.filter(score__gte=40, score__lt=70)

    if score_filter == "low":
        leads = leads.filter(score__lt=40)

    total_leads = Lead.objects.count()
    high_score_leads = Lead.objects.filter(score__gte=70).count()
    emails_found = Lead.objects.exclude(email__isnull=True).exclude(email="").count()
    no_website_leads = Lead.objects.filter(website__isnull=True).count() + Lead.objects.filter(website="").count()

    context = {
        "leads": leads,
        "total_leads": total_leads,
        "high_score_leads": high_score_leads,
        "emails_found": emails_found,
        "no_website_leads": no_website_leads,
        "query": query,
        "score_filter": score_filter,
    }

    return render(request, "leads/dashboard.html", context)


def generate_leads(request):
    if request.method == "POST":
        niche = request.POST.get("niche")
        location = request.POST.get("location")

        raw_leads = get_real_leads(niche, location)

        for item in raw_leads:
            website = item.get("website")

            email = None
            if website:
                email = extract_email_from_website(website)

            item["email"] = email
            item["opportunity"] = detect_opportunity(item)
            item["score"] = calculate_score(item)
            item["outreach_message"] = generate_message(item)

            Lead.objects.create(
                business_name=item["business_name"],
                niche=item["niche"],
                location=item["location"],
                website=item["website"],
                email=item["email"],
                phone=item["phone"],
                rating=item["rating"],
                opportunity=item["opportunity"],
                score=item["score"],
                outreach_message=item["outreach_message"],
            )

        messages.success(request, "Real leads generated successfully.")
        return redirect("dashboard")

    return render(request, "leads/generate.html")


def upload_csv(request):
    if request.method == "POST":
        csv_file = request.FILES.get("csv_file")

        if not csv_file:
            messages.error(request, "Please upload a CSV file.")
            return redirect("upload_csv")

        try:
            df = pd.read_csv(csv_file)

            required_columns = ["business_name", "niche", "location", "website", "phone", "rating"]

            for col in required_columns:
                if col not in df.columns:
                    messages.error(request, f"Missing required column: {col}")
                    return redirect("upload_csv")

            for _, row in df.iterrows():
                website = str(row.get("website", "")).strip()

                if website.lower() in ["nan", "none"]:
                    website = ""

                email = None
                if website:
                    email = extract_email_from_website(website)

                item = {
                    "business_name": str(row.get("business_name", "")).strip(),
                    "niche": str(row.get("niche", "")).strip(),
                    "location": str(row.get("location", "")).strip(),
                    "website": website,
                    "phone": str(row.get("phone", "")).strip(),
                    "rating": float(row.get("rating", 0)),
                    "email": email,
                }

                item["opportunity"] = detect_opportunity(item)
                item["score"] = calculate_score(item)
                item["outreach_message"] = generate_message(item)

                Lead.objects.create(
                    business_name=item["business_name"],
                    niche=item["niche"],
                    location=item["location"],
                    website=item["website"],
                    email=item["email"],
                    phone=item["phone"],
                    rating=item["rating"],
                    opportunity=item["opportunity"],
                    score=item["score"],
                    outreach_message=item["outreach_message"],
                )

            messages.success(request, "CSV uploaded and leads analyzed successfully.")
            return redirect("dashboard")

        except Exception as e:
            messages.error(request, f"Error: {e}")
            return redirect("upload_csv")

    return render(request, "leads/upload_csv.html")


def export_csv(request):
    leads = Lead.objects.all().values()

    df = pd.DataFrame(leads)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="leads.csv"'

    df.to_csv(path_or_buf=response, index=False)

    return response

def clear_leads(request):
    Lead.objects.all().delete()
    messages.success(request, "All leads cleared successfully.")
    return redirect("dashboard")

def home(request):
    return render(request, "pages/home.html")

def features(request):
    return render(request, "pages/features.html")

def pricing(request):
    return render(request, "pages/pricing.html")

def contact(request):
    return render(request, "pages/contact.html")