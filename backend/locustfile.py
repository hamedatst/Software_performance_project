from locust import HttpUser, task, between
import csv

class MovieSearchUser(HttpUser):
    wait_time = between(1, 1)  # closed-loop: wait 1s between tasks

    def on_start(self):
        # Load sampled queries from a CSV file
        self.queries = []
        try:
            with open('queries.csv', newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row:
                        self.queries.append(row[0])
        except FileNotFoundError:
            print("queries.csv not found. Please generate your queries list first.")
        self.index = 0

    @task
    def search_movie(self):
        # Closed-loop: pick next query, wrap around
        if not self.queries:
            return
        q = self.queries[self.index]
        self.index = (self.index + 1) % len(self.queries)
        # Send GET request to the search endpoint
        self.client.get(f"/imdb/?q={q}", name="/imdb/search")
