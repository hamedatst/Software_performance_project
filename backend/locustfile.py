from locust import HttpUser, task, between
import csv
import os
import time

class MovieSearchUser(HttpUser):
    wait_time = between(1, 1)

    def on_start(self):
        # load queries
        self.queries = []
        try:
            with open("/home/hamed/Desktop/software_project/backend/queries.csv", newline="", encoding="utf-8") as f:
                self.queries = [row[0] for row in csv.reader(f) if row]
        except FileNotFoundError:
            print("queries.csv not found.")
        self.index = 0

        # ensure output CSV has header
        if not os.path.isfile("search_results.csv"):
            with open("search_results.csv", "a", newline="", encoding="utf-8") as out:
                writer = csv.writer(out)
                writer.writerow(["query", "response_time_ms", "status_code"])

    @task(1)
    def view_index(self):
        self.client.get("/imdb/", name="/imdb/")

    @task(2)
    def search_movie(self):
        if not self.queries:
            return

        # pick next query
        q = self.queries[self.index]
        self.index = (self.index + 1) % len(self.queries)

        # time the request
        start = time.time()
        response = self.client.get("/imdb/?q={}".format(q), name="/imdb/search")
        elapsed_ms = (time.time() - start) * 1000

        # append to CSV
        with open("search_results.csv", "a", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow([q, f"{elapsed_ms:.2f}", response.status_code])

        # @task(1)
        # def run_step2(self):
        #     # POST to /imdb/step2/ so Django actually does the sampling & timing
        #     self.client.post(
        #         "/imdb/step2/",
        #         {"num_queries": 10000},
        #         name="/imdb/step2"
        #     )
