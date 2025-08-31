from django.db import models

# Create your models here.

class Artist(models.Model):
    name = models.CharField(max_length=50)
    biography = models.CharField(max_length=500)
    def __str__(self) -> str:
        return f"Name: {self.name}, Bio: {self.biography}"

class Album(models.Model):
    name = models.CharField(max_length=50)
    release_date = models.DateField(auto_now=True)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE)
    def __str__(self) -> str:
        return f"Name: {self.name}, Release date: {f'{self.release_date.year}/{self.release_date.month}/{self.release_date.day}'}, Artist: {self.artist}"

class Song(models.Model):
    name = models.CharField(max_length=50)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE)
    album = models.ForeignKey(Album, on_delete=models.CASCADE)
    def __str__(self) -> str:
        return f"Name: {self.name}, Artist: {self.artist}, Album: {self.album}"
