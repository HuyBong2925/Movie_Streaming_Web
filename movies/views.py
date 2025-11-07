from django.core.paginator import Paginator
from django.http import HttpResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from .forms import RatingForm


from .models import Movie, Watchlist,  Rating

def movie_list(request):
    qs = Movie.objects.all().order_by('-created_at')
    paginator = Paginator(qs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'movies/movie_list.html', {'page_obj': page_obj})

def movie_detail(request, slug):
    movie = get_object_or_404(Movie, slug=slug)

    # Episode (nếu là series)
    episode = None
    if movie.is_series:
        ep_no = request.GET.get("ep")
        if ep_no:
            episode = movie.episodes.filter(episode_number=ep_no).first()

    # Watchlist (bạn đã làm)
    in_watchlist = False
    if request.user.is_authenticated:
        in_watchlist = Watchlist.objects.filter(user=request.user, movie=movie).exists()

    # ✅ Rating aggregates + form hiện có của user
    agg = movie.ratings.aggregate(avg=Avg("score"), count=Count("id"))
    avg_score = agg["avg"]
    rating_count = agg["count"]

    user_rating = None
    rating_form = None
    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(user=request.user, movie=movie).first()
        rating_form = RatingForm(instance=user_rating)

    # Danh sách rating (comment) để hiển thị
    ratings_qs = movie.ratings.select_related("user").order_by("-created_at")

    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "episode": episode,
        "in_watchlist": in_watchlist,
        "avg_score": avg_score,
        "rating_count": rating_count,
        "rating_form": rating_form,
        "user_rating": user_rating,
        "ratings": ratings_qs,   # đơn giản, không phân trang; nếu cần, dùng Paginator
    })
def search(request):
    q = request.GET.get('q','').strip()
    movies = Movie.objects.none()
    if q:
        from django.db.models import Q
        movies = Movie.objects.filter(Q(title__icontains=q) | Q(description__icontains=q))
    return render(request, 'movies/search_results.html', {'movies': movies, 'query': q})

def watchlist(request):
    if not request.user.is_authenticated:
        return render(request, 'movies/watchlist.html', {'error': 'Bạn cần đăng nhập để xem watchlist.'})
    movies = request.user.watchlist.all()
    return render(request, 'movies/watchlist.html', {'movies': movies})

def favorite(request):
    if not request.user.is_authenticated:
        return render(request, 'movies/favorite.html', {'error': 'Bạn cần đăng nhập để xem phim yêu thích.'})
    movies = request.user.favorites.all()
    return render(request, 'movies/favorite.html', {'movies': movies})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()              # tạo user
            messages.success(request, "Đăng ký thành công! Bạn đã được đăng nhập.")
            auth_login(request, user)       # auto đăng nhập ngay sau đăng ký (có thể bỏ nếu muốn)
            next_url = request.POST.get('next') or '/'
            return redirect(next_url)
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required(login_url="login")
def add_to_watchlist(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    obj, created = Watchlist.objects.get_or_create(user=request.user, movie=movie)
    if created:
        messages.success(request, f'Đã thêm “{movie.title}” vào Watchlist.')
    else:
        messages.info(request, f'“{movie.title}” đã có trong Watchlist.')
    return redirect("movies:detail", slug=movie.slug)

@login_required(login_url="login")
def remove_from_watchlist(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    deleted, _ = Watchlist.objects.filter(user=request.user, movie=movie).delete()
    if deleted:
        messages.success(request, f'Đã xoá “{movie.title}” khỏi Watchlist.')
    return redirect("movies:detail", slug=movie.slug)

@login_required(login_url="login")
def my_watchlist(request):
    qs = (
        Watchlist.objects
        .filter(user=request.user)
        .select_related("movie")
    )
    paginator = Paginator(qs, 12)  # 12 phim/trang
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "movies/my_watchlist.html", {"page_obj": page_obj})

@login_required(login_url="login")
def rate_movie(request, slug):
    movie = get_object_or_404(Movie, slug=slug)
    instance = Rating.objects.filter(user=request.user, movie=movie).first()
    if request.method == "POST":
        form = RatingForm(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.movie = movie
            obj.save()
            messages.success(request, "Đã lưu đánh giá của bạn.")
        else:
            messages.error(request, "Dữ liệu không hợp lệ.")
    # quay lại trang chi tiết + anchor
    return HttpResponseRedirect(f"{movie.get_absolute_url() if hasattr(movie, 'get_absolute_url') else ''}/#ratings")

@login_required(login_url="login")
def delete_rating(request, pk):
    rating = get_object_or_404(Rating, pk=pk, user=request.user)
    movie_slug = rating.movie.slug
    if request.method == "POST":
        rating.delete()
        messages.info(request, "Đã xoá đánh giá của bạn.")
    return redirect("movies:detail", slug=movie_slug)
