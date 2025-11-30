from django.shortcuts import render
from django.db.models import Q
from .models import Movie, Ratings, Principal, Actors
from django.contrib.postgres.search import TrigramSimilarity



def index(request):
    query = request.GET.get('q', '').strip()
    movies_data = []

    if query:
        # 1) Trigram similarity search (requires pg_trgm extension & GIN indexes)
        base_qs = (
            Movie.objects
                 .annotate(
                     similarity=TrigramSimilarity('primary_title', query)
                              + TrigramSimilarity('original_title', query)
                 )
                 .filter(similarity__gt=0.1)  # adjust threshold as needed
                 .order_by('-similarity')
                 .only('tconst', 'primary_title', 'original_title', 'runtime_minutes')
        )

        # 2) Return only top 10 results
        top_movies = list(base_qs[:10])
        tconsts = [m.tconst for m in top_movies]

        # 3) Fetch related data in bulk
        ratings_qs = Ratings.objects.filter(tconst__in=tconsts)
        ratings_map = {r.tconst: r for r in ratings_qs}

        principals_qs = Principal.objects.filter(
            tconst__in=tconsts,
            category='actor'
        )
        actors_qs = Actors.objects.filter(
            nconst__in=[p.nconst for p in principals_qs]
        )
        actors_map = {a.nconst: a for a in actors_qs}

        # 4) Group actors by movie
        actors_by_movie = {tc: [] for tc in tconsts}
        for p in principals_qs:
            actor = actors_map.get(p.nconst)
            if actor:
                actors_by_movie[p.tconst].append(actor)

        # 5) Build final data list
        for m in top_movies:
            movies_data.append({
                'movie': m,
                'rating': ratings_map.get(m.tconst),
                'actors': actors_by_movie.get(m.tconst, []),
            })

    return render(request, 'index.html', {
        'movies_data': movies_data,
        'query': query,
    })

# your_app/views.py

import time
import random
import requests

from urllib.parse import quote_plus
from django.shortcuts import render
from django.urls import reverse

from .forms import QuerySetForm
from .models import Movie, Ratings

def step2(request):
    form = QuerySetForm(request.POST or None)
    results = []
    total_time_ms = None

    if request.method == 'POST' and form.is_valid():
        n = form.cleaned_data['num_queries']

        # 1) Fetch all (tconst, num_votes) 
        qs = Ratings.objects.all().values_list('tconst', 'num_votes')
        tconsts, weights = zip(*qs)

        # 2) Sample n titles with replacement
        sampled = random.choices(tconsts, weights=weights, k=n)

        # 3) Build the base search URL
        #    reverse('index') should give '/imdb/' if that's where your index view lives
        base_path = reverse('index')
        base_url = request.build_absolute_uri(base_path)

        # 4) For each sampled tconst, look up its title once
        titles = dict(
            Movie.objects.filter(tconst__in=sampled)
                         .values_list('tconst', 'primary_title')
        )

        # 5) Fire off each GET and time it
        for tc in sampled:
            title = titles.get(tc, tc)
            url = f"{base_url}?q={quote_plus(title)}"

            start = time.time()
            try:
                resp = requests.get(url, timeout=10)
                status = resp.status_code
            except Exception:
                status = 'ERR'
            elapsed = (time.time() - start) * 1000  # ms

            results.append({
                'tconst': tc,
                'title': title,
                'url': url,
                'status': status,
                'time_ms': int(elapsed),
            })

        # 6) Sum total
        total_time_ms = sum(r['time_ms'] for r in results)

    return render(request, 'step2.html', {
        'form': form,
        'results': results,
        'total_time_ms': total_time_ms,
    })