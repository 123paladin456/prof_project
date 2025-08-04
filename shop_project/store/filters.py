import django_filters
from django import forms
from .models import Product, Category

class ProductFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', widget=forms.TextInput(attrs={'class': 'form-control'}))
    price__gt = django_filters.NumberFilter(field_name='price', lookup_expr='gt', widget=forms.NumberInput(attrs={'class': 'form-control'}))
    price__lt = django_filters.NumberFilter(field_name='price', lookup_expr='lt', widget=forms.NumberInput(attrs={'class': 'form-control'}))
    category = django_filters.ModelChoiceFilter(queryset=Category.objects.all(), widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = Product
        fields = ['name', 'price__gt', 'price__lt', 'category']