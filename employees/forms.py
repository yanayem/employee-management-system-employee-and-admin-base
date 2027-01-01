# employees/forms.py
from django import forms
from .models import LeaveRequest

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["leave_type", "number_of_days", "start_date", "end_date", "reason"]
        widgets = {
            "leave_type": forms.Select(attrs={"class": "w-full p-2 rounded border"}),
            "number_of_days": forms.NumberInput(attrs={"class": "w-full p-2 rounded border"}),
            "start_date": forms.DateInput(attrs={"type": "date", "class": "w-full p-2 rounded border"}),
            "end_date": forms.DateInput(attrs={"type": "date", "class": "w-full p-2 rounded border"}),
            "reason": forms.Textarea(attrs={"rows": 3, "class": "w-full p-2 rounded border"}),
        }

    def __init__(self, *args, employee=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.employee = employee

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        number_of_days = cleaned_data.get("number_of_days")

        if number_of_days is not None and number_of_days <= 0:
            self.add_error("number_of_days", "Number of days must be greater than 0.")

        if start_date and end_date:
            if end_date < start_date:
                self.add_error("end_date", "End date cannot be earlier than start date.")
            elif self.employee is not None:
                overlap = LeaveRequest.objects.filter(
                    employee=self.employee,
                    status__in=["Pending", "Approved"],
                    start_date__lte=end_date,
                    end_date__gte=start_date,
                )
                if self.instance.pk:
                    overlap = overlap.exclude(pk=self.instance.pk)
                if overlap.exists():
                    raise forms.ValidationError(
                        "You already have a pending or approved leave request overlapping these dates."
                    )

        return cleaned_data
