from django.urls import path, re_path

from . import views

# Mêmes adresses que l'ancien site (en français, barre finale facultative)
urlpatterns = [
    path("", views.home, name="home"),
    re_path(r"^a-propos/?$", views.about, name="about"),
    re_path(r"^services/?$", views.services, name="services"),
    re_path(r"^partenaires/?$", views.partners_page, name="partners"),
    re_path(r"^realisations/?$", views.projects_page, name="projects"),
    re_path(r"^realisations/(?P<slug>[-a-z]+)/?$", views.album, name="album"),
    re_path(r"^contact/?$", views.contact, name="contact"),
    re_path(r"^confidentialite/?$", views.privacy, name="privacy"),
    re_path(r"^offres-emploi/?$", views.jobs, name="jobs"),
    re_path(r"^offres-emploi/(?P<slug>[-a-z0-9]+)/?$", views.job_detail, name="job_detail"),    path("langue/<str:lang>/", views.set_language, name="set_language"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("favicon.ico", views.favicon),
]
