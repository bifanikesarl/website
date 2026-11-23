from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("connexion/", views.LoginView.as_view(), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(next_page="dashboard:login"), name="logout"),
    path("", views.home, name="home"),
    path("reglages/", views.settings_view, name="settings"),
    path("textes/", views.texts_view, name="texts"),
    path("candidatures/", views.applications, name="applications"),
    path("candidatures/<int:pk>/", views.application_detail, name="application"),
    path("candidatures/<int:pk>/supprimer/", views.application_delete, name="application_delete"),
    path("candidatures/<int:pk>/<str:field>/", views.application_document, name="application_document"),
    path("messages/", views.messages_view, name="messages"),
    path("messages/<int:pk>/", views.message_detail, name="message"),
    path("messages/<int:pk>/supprimer/", views.message_delete, name="message_delete"),
    path("utilisateurs/", views.users, name="users"),
    path("utilisateurs/nouveau/", views.user_form, name="user_add"),
    path("utilisateurs/<int:pk>/", views.user_form, name="user_edit"),
    path("utilisateurs/<int:pk>/supprimer/", views.user_delete, name="user_delete"),
    path("mot-de-passe/", views.password_change, name="password"),
    path("maintenance/", views.maintenance_view, name="maintenance"),
    path("<slug:slug>/", views.object_list, name="list"),
    path("<slug:slug>/nouveau/", views.object_form, name="add"),
    path("<slug:slug>/<int:pk>/", views.object_form, name="edit"),
    path("<slug:slug>/<int:pk>/supprimer/", views.object_delete, name="delete"),
    path("<slug:slug>/<int:pk>/basculer/", views.object_toggle, name="toggle"),
    path("<slug:slug>/<int:pk>/<str:direction>/", views.object_move, name="move"),
]
