from django.db import models

class Lead(models.Model):
    business_name = models.CharField(max_length=255)
    niche = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    website = models.URLField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    rating = models.FloatField(default=0)
    opportunity = models.TextField(blank=True, null=True)
    score = models.IntegerField(default=0)
    outreach_message = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.business_name