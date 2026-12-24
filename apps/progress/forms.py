from django import forms

from .models import BodyMetric, Goal


class BodyMetricForm(forms.ModelForm):
    class Meta:
        model = BodyMetric
        fields = ("date", "weight_kg", "body_fat_pct", "chest_cm", "waist_cm", "hips_cm", "arms_cm", "thighs_cm")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ("type", "target_value", "target_date")
        widgets = {"target_date": forms.DateInput(attrs={"type": "date"})}
