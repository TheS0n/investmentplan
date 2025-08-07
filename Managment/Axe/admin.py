from django.contrib import admin
from .models import Stock, InvestmentPlan, InvestmentAllocation, Objective

admin.site.register(Stock)
admin.site.register(InvestmentPlan)
admin.site.register(InvestmentAllocation)
admin.site.register(Objective)
