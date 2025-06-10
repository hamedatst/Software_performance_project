from functools import partial

from django.db import models
from django.contrib.postgres.fields import ArrayField

# factor out the shared kwargs for tconst and nconst
TconstField = partial(
    models.CharField,
    max_length=20,
    db_column='tconst',
    help_text="Title identifier, e.g. 'tt0004972'"
)
NconstField = partial(
    models.CharField,
    max_length=20,
    db_column='nconst',
    help_text="Name identifier, e.g. 'nm0000001'"
)


class Movie(models.Model):
    tconst = TconstField(primary_key=True)
    title_type = models.CharField(
        max_length=50,
        db_column='titleType',
        help_text="Type of title, e.g. 'movie', 'short', 'tvSeries'"
    )
    primary_title = models.CharField(
        max_length=255,
        db_column='primaryTitle',
        help_text="The displayed title"
    )
    original_title = models.CharField(
        max_length=255,
        db_column='originalTitle',
        help_text="Original title, may differ by language"
    )
    is_adult = models.BooleanField(
        db_column='isAdult',
        help_text="True if adult-rated"
    )
    start_year = models.IntegerField(
        null=True,
        blank=True,
        db_column='startYear',
        help_text="Year of release (NULL if unknown)"
    )
    end_year = models.IntegerField(
        null=True,
        blank=True,
        db_column='endYear',
        help_text="Year series ended (NULL for movies or unknown)"
    )
    runtime_minutes = models.IntegerField(
        null=True,
        blank=True,
        db_column='runtimeMinutes',
        help_text="Duration in minutes"
    )
    genres = ArrayField(
        base_field=models.CharField(max_length=100),
        default=list,
        blank=True,
        db_column='genres',
        help_text="List of genres, e.g. ['Drama','War']"
    )

    class Meta:
        db_table = 'movies'
        verbose_name = 'Movie'
        verbose_name_plural = 'Movies'

    def __str__(self):
        return f"{self.primary_title} ({self.tconst})"


class Actors(models.Model):
    nconst = NconstField(primary_key=True)
    primary_name = models.CharField(
        max_length=255,
        db_column='primaryName',
        help_text="Person’s name"
    )
    birth_year = models.IntegerField(
        null=True,
        blank=True,
        db_column='birthYear',
        help_text="Year of birth (NULL if unknown)"
    )
    death_year = models.IntegerField(
        null=True,
        blank=True,
        db_column='deathYear',
        help_text="Year of death (NULL if still living or unknown)"
    )
    primary_profession = ArrayField(
        base_field=models.CharField(max_length=50),
        default=list,
        blank=True,
        db_column='primaryProfession',
        help_text="List of professions, e.g. ['actor','producer']"
    )

    class Meta:
        db_table = 'actors'
        verbose_name = 'Actor'
        verbose_name_plural = 'Actors'

    def __str__(self):
        return f"{self.primary_name} ({self.nconst})"


class Ratings(models.Model):
    tconst = TconstField(primary_key=True)
    average_rating = models.FloatField(
        db_column='averageRating',
        help_text="Average user rating, e.g. 6.1"
    )
    num_votes = models.IntegerField(
        db_column='numVotes',
        help_text="Number of votes contributing to the rating, e.g. 27442"
    )

    class Meta:
        db_table = 'ratings'
        verbose_name = 'Rating'
        verbose_name_plural = 'Ratings'

    def __str__(self):
        return f"{self.tconst}: {self.average_rating} ({self.num_votes} votes)"


class Principal(models.Model):
    tconst = TconstField()
    ordering = models.IntegerField(
        db_column='ordering',
        help_text="Credit order within the title"
    )
    nconst = NconstField()
    category = models.CharField(
        max_length=50,
        db_column='category',
        help_text="Credit category, e.g. 'actor', 'director'"
    )
    job = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        db_column='job',
        help_text="Job description if any (NULL otherwise)"
    )
    characters = models.JSONField(
        null=True,
        blank=True,
        db_column='characters',
        help_text='JSON array of character names, e.g. ["Jedburgh"]'
    )

    class Meta:
        db_table = 'principals'
        unique_together = (('tconst', 'ordering'),)
        verbose_name = 'Principal'
        verbose_name_plural = 'Principals'

    def __str__(self):
        return f"{self.tconst} #{self.ordering} – {self.category} ({self.nconst})"
