urlpatterns = [
    path("login/", views.login_page),
    path("logout", views.login_page),
    path("dashboard", views.login_page),
]