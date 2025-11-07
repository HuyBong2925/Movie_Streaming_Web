# movies/management/commands/seed_movies.py
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from movies.models import Genre, Movie

class Command(BaseCommand):
    help = "Seed sample genres and movies"

    def handle(self, *args, **options):
        genres = ['Hành động', 'Tình cảm', 'Hài', 'Kinh dị']
        for g in genres:
            Genre.objects.get_or_create(
            slug=slugify(g),
            defaults={"name": g}
            )

        # tạo vài movie demo (không include video file)
        sample = [
            {"title": "Demo Action", "description": "Phim hành động demo"},
            {"title": "Demo Romance", "description": "Phim tình cảm demo"},
            {"title": "Demo Series", "description": "Một series demo", "is_series": True},
        ]
        for s in sample:
            m, created = Movie.objects.get_or_create(
                title=s['title'],
                defaults={
                    'description': s.get('description',''),
                    'is_series': s.get('is_series', False),
                }
            )
            if created:
                # gán 1 genre ngẫu nhiên
                g = Genre.objects.order_by('?').first()
                if g:
                    m.genres.add(g)
                m.save()
                self.stdout.write(self.style.SUCCESS(f"Created movie {m.title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Movie {m.title} exists"))
