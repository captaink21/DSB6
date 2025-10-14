
import re
import requests
from bs4 import BeautifulSoup
from collections import Counter


class Links:

    URL_TMPL = "http://www.imdb.com/title/tt{}/"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
    }
    ID_MAP = {}

    def __init__(self, path_to_the_file):
        with open(path_to_the_file, 'r') as links:
            lines = links.readlines()
            for line in lines[1:1001]:
                movieid, imdbid = line.split(sep=',')[:2]
                Links.ID_MAP[int(movieid)] = imdbid
        self.movies_info = Links.get_imdb(range(1, 1001))

    @staticmethod
    def _get_title(soup):
        try:
            title_element = soup.find('span', {'data-testid': 'hero__primary-text'})
            title = title_element.string.strip()
        except Exception:
            title = None
        return title
    
    @staticmethod
    def _get_director(soup): 
        try: 
            director_element = soup.find('span', string='Director')
            if director_element is None: director_element = soup.find('a', string='Directors')
            director_element = director_element.find_parent('li').find(
                'a', class_='ipc-metadata-list-item__list-content-item ipc-metadata-list-item__list-content-item--link')
            director = director_element.string.strip() 
        except Exception:
            director = None
        return director
    
    @staticmethod
    def _get_budget(soup): 
        try: 
            budget_element = soup.find('span', string='Budget').find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item ipc-btn--not-interactable')
            budget = int(re.sub(r'[^\d]', '', budget_element.string.strip()))
        except Exception:
            budget = 0
        return budget

    @staticmethod
    def _get_gross(soup): 
        try:
            gross_element = soup.find('span', string='Gross worldwide').find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item ipc-btn--not-interactable')
            gross = int(re.sub(r'[^\d]', '', gross_element.string.strip()))
        except Exception:
            gross = 0
        return gross

    @staticmethod
    def _get_runtime(soup): 
        try:
            runtime_element = soup.find('span', string="Runtime").find_parent('li').find(
                'span', class_='ipc-metadata-list-item__list-content-item--subText')
            runtime = int(re.sub(r'[^\d]', '', runtime_element.string.strip()))
        except Exception:
            runtime = 0
        return runtime
    
    def get_imdb(list_of_movies, list_of_fields = ['Title', 'Director', 'Budget', 'Cumulative Worldwide Gross', 'Runtime']):
        imdb_info = list()
        session = requests.Session()
        for id in list_of_movies:
            response = session.get(Links.URL_TMPL.format(Links.ID_MAP[id]), headers=Links.HEADERS)
            if response.status_code != 200: raise Exception('The URL does not exist')
            soup = BeautifulSoup(response.text, 'html.parser')
            movie_info = [id]
            for field in list_of_fields:
                field_meaning = ''
                match field:
                    case 'Title': field_meaning = Links._get_title(soup)
                    case 'Director': field_meaning = Links._get_director(soup)
                    case 'Budget': field_meaning = Links._get_budget(soup)
                    case 'Cumulative Worldwide Gross': field_meaning = Links._get_gross(soup)
                    case 'Runtime': field_meaning = Links._get_runtime(soup)
                    case _: field_meaning = None
                movie_info.append(field_meaning)
            imdb_info.append(movie_info)
        imdb_info = sorted(imdb_info, key=lambda x: x[0])
        return imdb_info
        
    def top_directors(self, n):
        director_list = list()
        for movie in self.movies_info: director_list.append(movie[2])
        director_counts = Counter(director_list)
        directors = dict(director_counts.most_common(n ))
        return directors
        
    def most_expensive(self, n):
        budgets = dict()
        movies_budget = list()
        for movie in self.movies_info: movies_budget.append((movie[1], movie[3]))
        for movie, budget in sorted(movies_budget, key=lambda x: x[1], reverse=True)[:n]: budgets[movie] = budget
        return budgets
        
    def most_profitable(self, n):
        profits = dict()
        movies_profit = list()
        for movie in self.movies_info: movies_profit.append((movie[1], movie[4] - movie[3]))
        for movie, difference in sorted(movies_profit, key=lambda x: x[1], reverse=True)[:n]: profits[movie] = difference
        return profits
        
    def longest(self, n):
        runtimes = dict()
        movies_runtimes = list()
        for movie in self.movies_info: movies_runtimes.append((movie[1], movie[5]))
        for movie, runtime in sorted(movies_runtimes, key=lambda x: x[1], reverse=True)[:n]: runtimes[movie] = runtime
        return runtimes
        
    def top_cost_per_minute(self, n):
        costs = dict()
        movies_costs = list()
        for movie in self.movies_info: movies_costs.append((movie[1], round(movie[3] / movie[5], 2)))
        for movie, cost in sorted(movies_costs, key=lambda x: x[1], reverse=True)[:n]: costs[movie] = cost
        return costs
