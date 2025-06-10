from django import forms

class QuerySetForm(forms.Form):
    num_queries = forms.IntegerField(
        label="Number of queries",
        min_value=1,
        initial=10000,
        help_text="How many total movie‐title queries to generate"
    )
