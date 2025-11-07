from django.contrib import admin
from .models import Movie, Genre, Episode, Rating, Watchlist

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    list_display = ('title', 'is_series', 'release_date', 'created_at')
    search_fields = ('title',)
    list_filter = ('is_series', 'genres')

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name',)

@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ('movie', 'episode_number', 'title')

@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "added_at")
    list_filter = ("user", )
    search_fields = ("user__username", "movie__title")

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("movie", "user", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("movie__title", "user__username", "comment")
