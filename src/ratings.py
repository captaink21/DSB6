import sys
from datetime import datetime
from collections import Counter, defaultdict


class Ratings:
    def __init__(self, path_to_ratings, path_to_movies):
        self.path_to_ratings = path_to_ratings
        self.path_to_movies = path_to_movies
        self.movies = Ratings.Movies(self.path_to_ratings, self.path_to_movies, self._lines_generator)
        self.users = Ratings.Users(self.path_to_ratings, self.path_to_movies, self._lines_generator)

    def _lines_generator(self, path):
        with open(path, "r", encoding="utf-8") as f:
            next(f)
            for line in f:
                yield line.strip().split(",")

    class Movies:
        def __init__(self, path_to_ratings, path_to_movies, lines_generator):
            self.path_to_ratings = path_to_ratings
            self.path_to_movies = path_to_movies
            self.lines_generator = lines_generator
            self.movie_titles = self._load_movie_titles()

        def _load_movie_titles(self):
            movie_titles = {}
            for line in self.lines_generator(self.path_to_movies):
                movie_id, title, *_ = line
                movie_titles[movie_id] = title
            return movie_titles

        def get_ratings(self):
            return self.lines_generator(self.path_to_ratings)

        def _calculate_metric(self, data_dict, metric):
            results = {}
            for key, ratings in data_dict.items():
                if metric == 'average':
                    val = sum(ratings) / len(ratings)
                elif metric == 'median':
                    sorted_r = sorted(ratings)
                    mid = len(sorted_r) // 2
                    val = (sorted_r[mid] if len(sorted_r) % 2 else (sorted_r[mid - 1] + sorted_r[mid]) / 2)
                results[key] = round(val, 2)
            return results

        def _calculate_variance(self, data_dict):
            variances = {}
            for key, ratings in data_dict.items():
                mean = sum(ratings) / len(ratings)
                variance = sum((r - mean) ** 2 for r in ratings) / len(ratings)
                variances[key] = round(variance, 2)
            return variances

        def _id_to_title(self, data_dict):
            titled = {}
            for movie_id, value in data_dict.items():
                title = self.movie_titles.get(movie_id, movie_id)
                titled[title] = value
            return titled


        def dist_by_year(self):
            """
            The method returns a dict where the keys are years and the values are counts. 
            Sort it by years ascendingly. You need to extract years from timestamps.
            """

            counter = Counter()
            for line in self.get_ratings():
                timestamp = int(line[3])
                year = datetime.fromtimestamp(timestamp).year
                counter[year] += 1
            return dict(sorted(counter.items()))

        def dist_by_rating(self):
            """
            The method returns a dict where the keys are ratings and the values are counts.
            Sort it by ratings ascendingly.
            """

            counter = Counter()
            for line in self.get_ratings():
                rating = float(line[2])
                counter[rating] += 1
            return dict(sorted(counter.items()))

        def top_by_num_of_ratings(self, n):
            """
            The method returns top-n movies by the number of ratings. 
            It is a dict where the keys are movie titles and the values are numbers.
     Sort it by numbers descendingly.
            """

            counter = Counter()
            for line in self.get_ratings():
                movie_id = line[1]
                counter[movie_id] += 1
            top = dict(counter.most_common(n))
            return self._id_to_title(top)

        def top_by_ratings(self, n, metric='average'):
            """
            The method returns top-n movies by the average or median of the ratings.
            It is a dict where the keys are movie titles and the values are metric values.
            Sort it by metric descendingly.
            The values should be rounded to 2 decimals.
            """

            movie_ratings = defaultdict(list)
            for line in self.get_ratings():
                movie_ratings[line[1]].append(float(line[2]))
            results = self._calculate_metric(movie_ratings, metric)
            top = dict(sorted(results.items(), key=lambda x: x[1], reverse=True)[:n])
            return self._id_to_title(top)

        def top_controversial(self, n):
            """
            The method returns top-n movies by the variance of the ratings.
            It is a dict where the keys are movie titles and the values are the variances.
          Sort it by variance descendingly.
            The values should be rounded to 2 decimals.
            """

            movie_ratings = defaultdict(list)
            for line in self.get_ratings():
                movie_ratings[line[1]].append(float(line[2]))
            variances = self._calculate_variance(movie_ratings)
            top = dict(sorted(variances.items(), key=lambda x: x[1], reverse=True)[:n])
            return self._id_to_title(top)

    class Users(Movies):
        """
        In this class, three methods should work. 
        The 1st returns the distribution of users by the number of ratings made by them.
        The 2nd returns the distribution of users by average or median ratings made by them.
        The 3rd returns top-n users with the biggest variance of their ratings.
     Inherit from the class Movies. Several methods are similar to the methods from it.
        """


        def dist_by_num_of_ratings(self):
            counter = Counter()
            for line in self.get_ratings():
                counter[line[0]] += 1
            return dict(sorted(counter.items(), key=lambda x: x[1], reverse=True))

        def dist_by_average_rating(self, metric='average'):
            user_ratings = defaultdict(list)
            for line in self.get_ratings():
                user_ratings[line[0]].append(float(line[2]))
            results = self._calculate_metric(user_ratings, metric)
            return dict(sorted(results.items(), key=lambda x: x[1], reverse=True))

        def top_controversial_users(self, n):
            user_ratings = defaultdict(list)
            for line in self.get_ratings():
                user_ratings[line[0]].append(float(line[2]))
            variances = self._calculate_variance(user_ratings)
            return dict(sorted(variances.items(), key=lambda x: x[1], reverse=True)[:n])


if __name__ == "__main__":
    ratings = Ratings(sys.argv[1], sys.argv[2])
    print(ratings.movies.top_by_num_of_ratings(10))
