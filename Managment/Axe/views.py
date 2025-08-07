from django.shortcuts import render
import requests
from pulp import LpProblem, LpVariable, lpSum, LpMaximize, LpStatus

def homec(request):
    try:
        coins_data = requests.get(
            'https://api.coingecko.com/api/v3/coins/markets',
            params={
                'vs_currency': 'usd',
                'order': 'market_cap_desc',
                'per_page': 15,
                'page': 1,
                'sparkline': 'false'
            }, timeout=5
        ).json()
    except:
        coins_data = []

    solution = []
    stocks = []
    priorities = {}
    num_stocks = 3

    if request.method == 'POST':
        num_stocks = int(request.POST.get('num_stocks', 3))
        for i in range(num_stocks):
            stocks.append({
                'name': request.POST.get(f'name_{i}', f'Stock {i+1}'),
                'return': float(request.POST.get(f'return_{i}', 0)),
                'risk': float(request.POST.get(f'risk_{i}', 0)),
                'min': float(request.POST.get(f'min_{i}', 0)),
                'max': float(request.POST.get(f'max_{i}', 100)),
                'liquidity': float(request.POST.get(f'liquidity_{i}', 0)),
                'cost': float(request.POST.get(f'cost_{i}', 0)),
            })

        priorities = {
            'profit': int(request.POST.get('priority_profit', 1)),
            'risk': int(request.POST.get('priority_risk', 2)),
            'liquidity': int(request.POST.get('priority_liquidity', 3)),
            'diversity': int(request.POST.get('priority_diversity', 4)),
            'cost': int(request.POST.get('priority_cost', 5)),
        }

        normalized_weights = {k: (6 - v) / 15 for k, v in priorities.items()}

        prob = LpProblem("AdvancedPortfolioOptimization", LpMaximize)

        x = [
            LpVariable(f"x_{i}", lowBound=stocks[i]['min'], upBound=stocks[i]['max'])
            for i in range(num_stocks)
        ]

        # متغیرهای کمکی برای diversity
        d = [LpVariable(f"d_{i}", lowBound=0) for i in range(num_stocks)]
        avg_alloc = lpSum(x) / num_stocks

        for i in range(num_stocks):
            prob += d[i] >= x[i] - avg_alloc
            prob += d[i] >= avg_alloc - x[i]

        expected_return = lpSum([stocks[i]['return'] * x[i] for i in range(num_stocks)])
        portfolio_risk = lpSum([stocks[i]['risk'] * x[i] for i in range(num_stocks)])
        liquidity_score = lpSum([stocks[i]['liquidity'] * x[i] for i in range(num_stocks)])
        cost_total = lpSum([stocks[i]['cost'] * x[i] for i in range(num_stocks)])
        diversity_score = -lpSum(d)  # هر چی فاصله کمتر، تنوع بیشتر

        prob += (
            normalized_weights['profit'] * expected_return
            - normalized_weights['risk'] * portfolio_risk
            + normalized_weights['liquidity'] * liquidity_score
            + normalized_weights['diversity'] * diversity_score
            - normalized_weights['cost'] * cost_total
        )

        prob += lpSum(x) <= 100

        prob.solve()

        for i in range(num_stocks):
            solution.append({
                'name': stocks[i]['name'],
                'value': round(x[i].varValue or 0, 2),
            })

    else:
        stocks = [{
            'name': f'Stock {i+1}',
            'return': 0,
            'risk': 0,
            'min': 0,
            'max': 100,
            'liquidity': 0,
            'cost': 0,
        } for i in range(num_stocks)]

        priorities = {
            'profit': 1,
            'risk': 2,
            'liquidity': 3,
            'diversity': 4,
            'cost': 5,
        }

    return render(request, 'html/home.html', {
        'coins': coins_data,
        'solution': solution,
        'stocks': stocks,
        'priorities': priorities,
        'num_stocks': num_stocks,
        'stock_indices': list(range(num_stocks)),
    })
