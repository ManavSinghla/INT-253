from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse


# Q2 - Search
def search(request):
    items = {
        "apple": "Apple is a fruit",
        "python": "Python is a programming language",
        "django": "Django is a web framework"
    }

    keyword = request.GET.get("keyword")

    if keyword in items:
        return HttpResponse(items[keyword])
    else:
        return HttpResponse("not found")


# Q3 - Bank Account
def account(request, acc_id):
    accounts = {
        101: 5000,
        102: 10000,
        103: 7500
    }

    if acc_id in accounts:
        return HttpResponse(
            f"Account {acc_id} Balance: ₹{accounts[acc_id]}"
        )
    else:
        return HttpResponse(
            "<h1>Account Not Found</h1>",
            status=404
        ) 