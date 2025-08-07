from django.db import models

class User(models.Model):
    username = models.CharField(max_length=50, unique=True)    
    created_at = models.DateTimeField(auto_now_add=True)       

    def __str__(self):
        return self.username + ' '


class Stock(models.Model):
    symbol = models.CharField(max_length=10, unique=True)  
    name = models.CharField(max_length=100)               
    risk = models.FloatField()                             
    expected_return = models.FloatField()                 

    def __str__(self):
        return f"{self.symbol} - {self.name}"

class InvestmentPlan(models.Model):
    name = models.CharField(max_length=100)                
    total_budget = models.FloatField()                    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class InvestmentAllocation(models.Model):
    plan = models.ForeignKey(InvestmentPlan, on_delete=models.CASCADE, related_name='allocations')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    amount = models.FloatField()  

    def __str__(self):
        return f"{self.amount} on {self.stock.symbol} in {self.plan.name}"

class Objective(models.Model):
    plan = models.ForeignKey(InvestmentPlan, on_delete=models.CASCADE, related_name='objectives')
    name = models.CharField(max_length=100)     
    weight = models.FloatField(default=1.0)  

    def __str__(self):
        return f"{self.name} (weight: {self.weight}) in {self.plan.name}"
    
    
    
