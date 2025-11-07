from django.urls import path

from . import views


app_name = 'movies'

urlpatterns = [
    path('', views.movie_list, name='list'),
    path('search/', views.search, name='search'),
    path('<slug:slug>/', views.movie_detail, name='detail'),
    path("watchlist/add/<int:movie_id>/", views.add_to_watchlist, name="add_watchlist"),
    path("watchlist/remove/<int:movie_id>/", views.remove_from_watchlist, name="remove_watchlist"),
    path("watchlist/", views.my_watchlist, name="my_watchlist"),
    path("rate/<slug:slug>/", views.rate_movie, name="rate_movie"),
    path("ratings/<int:pk>/delete/", views.delete_rating, name="delete_rating"),
]
