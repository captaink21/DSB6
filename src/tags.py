from collections import Counter, OrderedDict


class Tags:
    def __init__(self, path_to_the_file):

        self.path = path_to_the_file
        self.data = self._load_data()

    def _load_data(self):

        data = []
        with open(self.path, encoding="utf-8") as f:
            lines = f.read().strip().split("\n")
            headers = lines[0].split(",") 
            for line in lines[1:1001]:
                values = line.split(",")
                if len(values) == len(headers):
                    row = dict(zip(headers, values))
                    if row["tag"].strip():
                        data.append(row)
        return data

    def most_words(self, n):
        tag_word_count = {}
        for row in self.data:
            tag = row["tag"].strip()
            if tag not in tag_word_count:
                tag_word_count[tag] = len(tag.split())

        sorted_tags = OrderedDict(
            sorted(tag_word_count.items(), key=lambda x: x[1], reverse=True)[:n]
        )
        return sorted_tags

    def longest(self, n):
        unique_tags = list({row["tag"].strip() for row in self.data})
        sorted_tags = sorted(unique_tags, key=lambda x: len(x), reverse=True)[:n]
        return sorted_tags

    def most_words_and_longest(self, n):
        most_words_tags = set(self.most_words(n).keys())
        longest_tags = set(self.longest(n))
        intersection = sorted(list(most_words_tags & longest_tags))
        return intersection
        
    def most_popular(self, n):
        counter = Counter(row["tag"].strip() for row in self.data)
        sorted_tags = OrderedDict(sorted(counter.items(), key=lambda x: x[1], reverse=True)[:n])
        return sorted_tags
        
    def tags_with(self, word):
        word = word.lower()
        tags_with_word = {
            row["tag"].strip()
            for row in self.data
            if word in row["tag"].lower()
        }
        return sorted(tags_with_word)
