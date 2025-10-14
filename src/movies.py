from collections import OrderedDict
import re


class Movies:

    def __init__(self, path_to_the_file):
        self.path = path_to_the_file
        self.data = self._load_data()
        
    def _load_data(self):
        with open(self.path, encoding='utf-8') as f:
            lines = f.read().strip().split('\n')
            headers = lines[0].split(',')
            data = []
            for line in lines[1:1001]:
                values = line.split(',')
                row = dict(zip(headers, values))
                data.append(row)
            return data

    def dist_by_release(self):

        release_years = {}

        for movie in self.data:
            title = movie["title"]
            match = re.search(r"\((\d{4})\)", title)
            if match:
                year = int(match.group(1))
                release_years[year] = release_years.get(year, 0) + 1

        sorted_years = OrderedDict(
            sorted(release_years.items(), key=lambda x: x[1], reverse=True)
        )
        return sorted_years

    def dist_by_genres(self):

        genres_count = {}

        for movie in self.data:
            genres = movie["genres"].split("|")
            for g in genres:
                genres_count[g] = genres_count.get(g, 0) + 1

        sorted_genres = OrderedDict(
            sorted(genres_count.items(), key=lambda x: x[1], reverse=True)
        )
        return sorted_genres

    def most_genres(self, n):

        movie_genres_count = {}

        for movie in self.data:
            title = movie["title"]
            genres = movie["genres"].split("|")
            movie_genres_count[title] = len(genres)

        sorted_movies = OrderedDict(
            sorted(movie_genres_count.items(), key=lambda x: x[1], reverse=True)[:n]
        )
        return sorted_movies
