"""Small hand-made fixtures for every solution in ../solutions.

Each entry maps a problem number to one or more scenarios. A scenario has:
  tables:   {table_name: (columns, rows)}
  expected: rows the query must return
  ordered:  True when the problem requires a specific row order
  check:    (optional) query to run after an UPDATE/DELETE solution
"""

N = None

CASES = {
    175: [dict(
        tables={
            "Person": (["personId", "lastName", "firstName"], [(1, "Rivera", "Ana"), (2, "Okafor", "Ben"), (3, "Lind", "Cara")]),
            "Address": (["addressId", "personId", "city", "state"], [(10, 2, "Lagos", "Lagos"), (11, 4, "Oslo", "Oslo")]),
        },
        expected=[("Ana", "Rivera", N, N), ("Ben", "Okafor", "Lagos", "Lagos"), ("Cara", "Lind", N, N)],
    )],
    176: [
        dict(tables={"Employee": (["id", "salary"], [(1, 100), (2, 200), (3, 300), (4, 300)])}, expected=[(200,)]),
        dict(tables={"Employee": (["id", "salary"], [(1, 100)])}, expected=[(N,)]),
    ],
    178: [dict(
        tables={"Scores": (["id", "score"], [(1, 3.5), (2, 3.65), (3, 4.0), (4, 3.85), (5, 4.0), (6, 3.65)])},
        expected=[(4.0, 1), (4.0, 1), (3.85, 2), (3.65, 3), (3.65, 3), (3.5, 4)], ordered=True,
    )],
    180: [dict(
        tables={"Logs": (["id", "num"], [(1, 1), (2, 1), (3, 1), (4, 2), (5, 1), (6, 2), (7, 2), (8, 2), (9, 3)])},
        expected=[(1,), (2,)],
    )],
    181: [dict(
        tables={"Employee": (["id", "name", "salary", "managerId"],
                             [(1, "Ivy", 70000, 3), (2, "Raj", 80000, 4), (3, "Tom", 60000, N), (4, "Lea", 90000, N)])},
        expected=[("Ivy",)],
    )],
    182: [dict(
        tables={"Person": (["id", "email"], [(1, "a@x.io"), (2, "c@x.io"), (3, "a@x.io"), (4, "b@x.io"), (5, "b@x.io"), (6, "b@x.io")])},
        expected=[("a@x.io",), ("b@x.io",)],
    )],
    183: [dict(
        tables={
            "Customers": (["id", "name"], [(1, "Ana"), (2, "Ben"), (3, "Cara"), (4, "Dev")]),
            "Orders": (["id", "customerId"], [(1, 3), (2, 1)]),
        },
        expected=[("Ben",), ("Dev",)],
    )],
    184: [dict(
        tables={
            "Employee": (["id", "name", "salary", "departmentId"],
                         [(1, "Ana", 70000, 1), (2, "Ben", 90000, 1), (3, "Cy", 80000, 2), (4, "Di", 60000, 2), (5, "Ed", 90000, 1)]),
            "Department": (["id", "name"], [(1, "IT"), (2, "Sales")]),
        },
        expected=[("IT", "Ben", 90000), ("IT", "Ed", 90000), ("Sales", "Cy", 80000)],
    )],
    185: [dict(
        tables={
            "Employee": (["id", "name", "salary", "departmentId"], [
                (1, "Ana", 85000, 1), (2, "Ben", 80000, 1), (3, "Cy", 60000, 1), (4, "Di", 90000, 1),
                (5, "Ed", 69000, 1), (6, "Fi", 85000, 1), (7, "Gus", 50000, 2), (8, "Hal", 70000, 2)]),
            "Department": (["id", "name"], [(1, "IT"), (2, "Sales")]),
        },
        expected=[("IT", "Di", 90000), ("IT", "Ana", 85000), ("IT", "Fi", 85000), ("IT", "Ben", 80000),
                  ("Sales", "Hal", 70000), ("Sales", "Gus", 50000)],
    )],
    196: [dict(
        tables={"Person": (["id", "email"], [(1, "a@x.io"), (2, "b@x.io"), (3, "a@x.io"), (4, "b@x.io"), (5, "c@x.io")])},
        check="SELECT id, email FROM Person ORDER BY id",
        expected=[(1, "a@x.io"), (2, "b@x.io"), (5, "c@x.io")], ordered=True,
    )],
    197: [dict(
        tables={"Weather": (["id", "recordDate", "temperature"], [
            (1, "2024-01-01", 10), (2, "2024-01-02", 25), (3, "2024-01-03", 20),
            (4, "2024-01-04", 30), (5, "2024-01-06", 40), (6, "2023-12-31", 5)])},
        expected=[(1,), (2,), (4,)],
    )],
    262: [dict(
        tables={
            "Users": (["users_id", "banned", "role"], [
                (1, "No", "client"), (2, "Yes", "client"), (3, "No", "client"),
                (10, "No", "driver"), (11, "No", "driver"), (12, "Yes", "driver")]),
            "Trips": (["id", "client_id", "driver_id", "city_id", "status", "request_at"], [
                (1, 1, 10, 1, "completed", "2013-10-01"),
                (2, 2, 11, 1, "cancelled_by_driver", "2013-10-01"),
                (3, 3, 12, 1, "completed", "2013-10-01"),
                (4, 3, 10, 1, "cancelled_by_client", "2013-10-01"),
                (5, 1, 11, 1, "completed", "2013-10-02"),
                (6, 3, 11, 1, "cancelled_by_driver", "2013-10-03"),
                (7, 1, 10, 1, "completed", "2013-10-03"),
                (8, 1, 10, 1, "cancelled_by_client", "2013-10-04")]),
        },
        expected=[("2013-10-01", 0.5), ("2013-10-02", 0.0), ("2013-10-03", 0.5)],
    )],
    550: [dict(
        tables={"Activity": (["player_id", "device_id", "event_date", "games_played"], [
            (1, 2, "2016-03-01", 5), (1, 2, "2016-03-02", 6), (1, 2, "2016-05-01", 1),
            (2, 3, "2017-06-25", 1),
            (3, 1, "2016-03-02", 0), (3, 4, "2018-07-03", 5),
            (4, 1, "2020-01-01", 2), (4, 1, "2020-01-02", 2)])},
        expected=[(0.5,)],
    )],
    570: [dict(
        tables={"Employee": (["id", "name", "department", "managerId"], [
            (101, "John", "A", N), (102, "Dan", "A", 101), (103, "James", "A", 101), (104, "Amy", "A", 101),
            (105, "Anne", "A", 101), (106, "Ron", "B", 101), (107, "Kim", "B", N), (108, "Lu", "B", 107)])},
        expected=[("John",)],
    )],
    577: [dict(
        tables={
            "Employee": (["empId", "name", "supervisor", "salary"], [(1, "Ann", N, 4000), (2, "Bo", 1, 2000), (3, "Cid", 1, 1500), (4, "Dot", 1, 3000)]),
            "Bonus": (["empId", "bonus"], [(2, 500), (4, 2000)]),
        },
        expected=[("Ann", N), ("Bo", 500), ("Cid", N)],
    )],
    584: [dict(
        tables={"Customer": (["id", "name", "referee_id"], [(1, "Amal", N), (2, "Bea", N), (3, "Cyd", 2), (4, "Dag", N), (5, "Eli", 1), (6, "Fox", 2)])},
        expected=[("Amal",), ("Bea",), ("Dag",), ("Eli",)],
    )],
    585: [dict(
        tables={"Insurance": (["pid", "tiv_2015", "tiv_2016", "lat", "lon"], [
            (1, 10, 5, 10, 10), (2, 20, 20, 20, 20), (3, 10, 30, 20, 20), (4, 10, 40, 40, 40)])},
        expected=[(45.0,)],
    )],
    595: [dict(
        tables={"World": (["name", "continent", "area", "population", "gdp"], [
            ("Bigland", "X", 3500000, 1000000, 0), ("Peopleland", "X", 100000, 30000000, 0), ("Smallland", "X", 1000, 2000, 0)])},
        expected=[("Bigland", 1000000, 3500000), ("Peopleland", 30000000, 100000)],
    )],
    596: [dict(
        tables={"Courses": (["student", "class"], [
            ("A", "Math"), ("B", "Math"), ("C", "Math"), ("D", "Math"), ("E", "Math"), ("F", "English"), ("G", "English")])},
        expected=[("Math",)],
    )],
    601: [dict(
        tables={"Stadium": (["id", "visit_date", "people"], [
            (1, "2024-03-01", 120), (2, "2024-03-02", 130), (3, "2024-03-03", 50), (4, "2024-03-04", 100),
            (5, "2024-03-05", 300), (6, "2024-03-06", 101), (7, "2024-03-07", 20), (8, "2024-03-08", 500), (9, "2024-03-09", 600)])},
        expected=[(4, "2024-03-04", 100), (5, "2024-03-05", 300), (6, "2024-03-06", 101)], ordered=True,
    )],
    602: [dict(
        tables={"RequestAccepted": (["requester_id", "accepter_id", "accept_date"], [
            (1, 2, "2016-06-03"), (1, 3, "2016-06-08"), (2, 3, "2016-06-08"), (3, 4, "2016-06-09")])},
        expected=[(3, 3)],
    )],
    608: [
        dict(tables={"Tree": (["id", "p_id"], [(1, N), (2, 1), (3, 1), (4, 2), (5, 2)])},
             expected=[(1, "Root"), (2, "Inner"), (3, "Leaf"), (4, "Leaf"), (5, "Leaf")]),
        dict(tables={"Tree": (["id", "p_id"], [(1, N)])}, expected=[(1, "Root")]),
    ],
    610: [dict(
        tables={"Triangle": (["x", "y", "z"], [(13, 15, 30), (10, 20, 15), (1, 2, 3)])},
        expected=[(13, 15, 30, "No"), (10, 20, 15, "Yes"), (1, 2, 3, "No")],
    )],
    619: [
        dict(tables={"MyNumbers": (["num"], [(8,), (8,), (3,), (3,), (1,), (4,), (5,), (6,)])}, expected=[(6,)]),
        dict(tables={"MyNumbers": (["num"], [(8,), (8,), (7,), (7,)])}, expected=[(N,)]),
    ],
    620: [dict(
        tables={"Cinema": (["id", "movie", "description", "rating"], [
            (1, "Alpha", "fun", 7.0), (2, "Beta", "fun", 9.0), (3, "Gamma", "boring", 8.0), (4, "Delta", "fun", 6.0), (5, "Epsilon", "great", 8.5)])},
        expected=[(5, "Epsilon", "great", 8.5), (1, "Alpha", "fun", 7.0)], ordered=True,
    )],
    626: [
        dict(tables={"Seat": (["id", "student"], [(1, "A"), (2, "B"), (3, "C"), (4, "D"), (5, "E")])},
             expected=[(1, "B"), (2, "A"), (3, "D"), (4, "C"), (5, "E")], ordered=True),
        dict(tables={"Seat": (["id", "student"], [(1, "A"), (2, "B")])},
             expected=[(1, "B"), (2, "A")], ordered=True),
    ],
    627: [dict(
        tables={"Salary": (["id", "name", "sex", "salary"], [(1, "A", "m", 2500), (2, "B", "f", 1500), (3, "C", "m", 5500)])},
        check="SELECT id, sex FROM Salary ORDER BY id",
        expected=[(1, "f"), (2, "m"), (3, "f")], ordered=True,
    )],
    1045: [dict(
        tables={
            "Customer": (["customer_id", "product_key"], [(1, 5), (2, 6), (3, 5), (3, 6), (1, 6), (1, 6)]),
            "Product": (["product_key"], [(5,), (6,)]),
        },
        expected=[(1,), (3,)],
    )],
    1068: [dict(
        tables={
            "Sales": (["sale_id", "product_id", "year", "quantity", "price"], [(1, 100, 2008, 10, 5000), (2, 200, 2011, 15, 9000)]),
            "Product": (["product_id", "product_name"], [(100, "Kettle"), (200, "Toaster"), (300, "Lamp")]),
        },
        expected=[("Kettle", 2008, 5000), ("Toaster", 2011, 9000)],
    )],
    1070: [dict(
        tables={"Sales": (["sale_id", "product_id", "year", "quantity", "price"], [
            (1, 100, 2008, 10, 5000), (2, 100, 2008, 12, 4000), (3, 100, 2009, 9, 6000), (4, 200, 2011, 15, 9000)])},
        expected=[(100, 2008, 10, 5000), (100, 2008, 12, 4000), (200, 2011, 15, 9000)],
    )],
    1075: [dict(
        tables={
            "Project": (["project_id", "employee_id"], [(1, 1), (1, 2), (1, 3), (2, 1), (2, 4)]),
            "Employee": (["employee_id", "name", "experience_years"], [(1, "A", 3), (2, "B", 2), (3, "C", 1), (4, "D", 2)]),
        },
        expected=[(1, 2.0), (2, 2.5)],
    )],
    1141: [dict(
        tables={"Activity": (["user_id", "session_id", "activity_date", "activity_type"], [
            (1, 1, "2019-06-27", "open_session"), (1, 2, "2019-06-28", "open_session"), (2, 3, "2019-06-28", "scroll_down"),
            (3, 4, "2019-07-27", "send_message"), (3, 4, "2019-07-27", "end_session"), (4, 5, "2019-07-28", "open_session")])},
        expected=[("2019-06-28", 2), ("2019-07-27", 1)],
    )],
    1148: [dict(
        tables={"Views": (["article_id", "author_id", "viewer_id", "view_date"], [
            (1, 3, 5, "2019-08-01"), (1, 3, 6, "2019-08-02"), (2, 7, 7, "2019-08-01"), (2, 7, 6, "2019-08-02"),
            (4, 7, 1, "2019-07-22"), (3, 4, 4, "2019-07-21"), (3, 4, 4, "2019-07-21")])},
        expected=[(4,), (7,)], ordered=True,
    )],
    1164: [dict(
        tables={"Products": (["product_id", "new_price", "change_date"], [
            (1, 15, "2019-08-10"), (1, 25, "2019-08-16"), (1, 99, "2019-08-20"), (2, 40, "2019-08-01"), (3, 70, "2019-09-01")])},
        expected=[(1, 25), (2, 40), (3, 10)],
    )],
    1174: [dict(
        tables={"Delivery": (["delivery_id", "customer_id", "order_date", "customer_pref_delivery_date"], [
            (1, 1, "2019-08-01", "2019-08-02"), (2, 1, "2019-08-05", "2019-08-05"),
            (3, 2, "2019-08-02", "2019-08-02"), (4, 3, "2019-08-11", "2019-08-11"),
            (5, 4, "2019-08-09", "2019-08-10"), (6, 4, "2019-08-12", "2019-08-12")])},
        expected=[(50.0,)],
    )],
    1193: [dict(
        tables={"Transactions": (["id", "country", "state", "amount", "trans_date"], [
            (1, "US", "approved", 1500, "2018-12-18"), (2, "US", "declined", 700, "2018-12-19"),
            (3, "US", "approved", 300, "2019-01-01"), (4, "DE", "declined", 900, "2019-01-07")])},
        expected=[("2018-12", "US", 2, 1, 2200, 1500), ("2019-01", "US", 1, 1, 300, 300), ("2019-01", "DE", 1, 0, 900, 0)],
    )],
    1204: [dict(
        tables={"Queue": (["person_id", "person_name", "weight", "turn"], [
            (1, "A", 300, 1), (2, "B", 400, 3), (3, "C", 200, 2), (4, "D", 100, 4), (5, "E", 50, 5)])},
        expected=[("D",)],
    )],
    1211: [dict(
        tables={"Queries": (["query_name", "result", "position", "rating"], [
            ("Q1", "r1", 1, 5), ("Q1", "r2", 2, 2), ("Q2", "r3", 4, 4), (N, "r4", 1, 1)])},
        expected=[("Q1", 3.0, 50.0), ("Q2", 1.0, 0.0)],
    )],
    1251: [dict(
        tables={
            "Prices": (["product_id", "start_date", "end_date", "price"], [
                (1, "2019-02-17", "2019-02-28", 5), (1, "2019-03-01", "2019-03-22", 20),
                (2, "2019-02-01", "2019-02-20", 15), (3, "2019-02-01", "2019-02-20", 10)]),
            "UnitsSold": (["product_id", "purchase_date", "units"], [
                (1, "2019-02-25", 100), (1, "2019-03-01", 15), (2, "2019-02-10", 200)]),
        },
        expected=[(1, 6.96), (2, 15.0), (3, 0)],
    )],
    1280: [dict(
        tables={
            "Students": (["student_id", "student_name"], [(1, "Ana"), (2, "Bo")]),
            "Subjects": (["subject_name"], [("Math",), ("Art",)]),
            "Examinations": (["student_id", "subject_name"], [(1, "Math"), (1, "Math"), (2, "Art")]),
        },
        expected=[(1, "Ana", "Art", 0), (1, "Ana", "Math", 2), (2, "Bo", "Art", 1), (2, "Bo", "Math", 0)], ordered=True,
    )],
    1321: [dict(
        tables={"Customer": (["customer_id", "name", "visited_on", "amount"], [
            (1, "a", "2019-01-01", 100), (2, "b", "2019-01-02", 110), (3, "c", "2019-01-03", 120),
            (4, "d", "2019-01-04", 130), (5, "e", "2019-01-05", 110), (6, "f", "2019-01-06", 140),
            (7, "g", "2019-01-07", 150), (8, "h", "2019-01-08", 80), (9, "i", "2019-01-08", 50)])},
        expected=[("2019-01-07", 860, 122.86), ("2019-01-08", 890, 127.14)], ordered=True,
    )],
    1327: [dict(
        tables={
            "Products": (["product_id", "product_name", "product_category"], [(1, "Laptop", "Tech"), (2, "Mouse", "Tech"), (3, "Desk", "Home")]),
            "Orders": (["product_id", "order_date", "unit"], [
                (1, "2020-02-05", 60), (1, "2020-02-10", 50), (1, "2020-03-01", 100), (2, "2020-02-11", 99), (3, "2020-02-29", 100)]),
        },
        expected=[("Laptop", 110), ("Desk", 100)],
    )],
    1341: [dict(
        tables={
            "Movies": (["movie_id", "title"], [(1, "Orbit"), (2, "Harbor"), (3, "Zephyr")]),
            "Users": (["user_id", "name"], [(1, "Zed"), (2, "Harbor"), (3, "Bob")]),
            "MovieRating": (["movie_id", "user_id", "rating", "created_at"], [
                (1, 1, 5, "2020-02-11"), (2, 1, 3, "2020-02-12"), (1, 2, 3, "2020-02-13"),
                (2, 2, 5, "2020-02-14"), (3, 3, 5, "2020-01-20")]),
        },
        expected=[("Harbor",), ("Harbor",)], ordered=True,
    )],
    1378: [dict(
        tables={
            "Employees": (["id", "name"], [(1, "Ana"), (7, "Bo"), (11, "Cy")]),
            "EmployeeUNI": (["id", "unique_id"], [(7, 1), (11, 2)]),
        },
        expected=[(N, "Ana"), (1, "Bo"), (2, "Cy")],
    )],
    1484: [dict(
        tables={"Activities": (["sell_date", "product"], [
            ("2024-01-02", "pen"), ("2024-01-01", "ink"), ("2024-01-01", "book"), ("2024-01-01", "ink"), ("2024-01-02", "apple")])},
        expected=[("2024-01-01", 2, "book,ink"), ("2024-01-02", 2, "apple,pen")], ordered=True,
    )],
    1517: [dict(
        tables={"Users": (["user_id", "name", "mail"], [
            (1, "a", "ana@leetcode.com"), (2, "b", "b_o.b-1@leetcode.com"), (3, "c", "1ana@leetcode.com"),
            (4, "d", "ana@leetcode?com"), (5, "e", "ana@LEETCODE.COM"), (6, "f", "ana#x@leetcode.com"),
            (7, "g", ".ana@leetcode.com"), (8, "h", "ana@leetcodexcom")])},
        expected=[(1, "a", "ana@leetcode.com"), (2, "b", "b_o.b-1@leetcode.com")],
    )],
    1527: [dict(
        tables={"Patients": (["patient_id", "patient_name", "conditions"], [
            (1, "A", "DIAB100 MYOP"), (2, "B", "ACNE DIAB100"), (3, "C", "ACNE +DIAB100"),
            (4, "D", "YFEV COUGH"), (5, "E", ""), (6, "F", "DIAB201")])},
        expected=[(1, "A", "DIAB100 MYOP"), (2, "B", "ACNE DIAB100")],
    )],
    1581: [dict(
        tables={
            "Visits": (["visit_id", "customer_id"], [(1, 10), (2, 10), (3, 20), (4, 30), (5, 30), (6, 10)]),
            "Transactions": (["transaction_id", "visit_id", "amount"], [(1, 1, 100), (2, 1, 50), (3, 4, 70)]),
        },
        expected=[(10, 2), (20, 1), (30, 1)],
    )],
    1633: [dict(
        tables={
            "Users": (["user_id", "user_name"], [(1, "a"), (2, "b"), (3, "c")]),
            "Register": (["contest_id", "user_id"], [(1, 1), (1, 2), (1, 3), (3, 2), (2, 1)]),
        },
        expected=[(1, 100.0), (2, 33.33), (3, 33.33)], ordered=True,
    )],
    1661: [dict(
        tables={"Activity": (["machine_id", "process_id", "activity_type", "timestamp"], [
            (0, 0, "start", 0.5), (0, 0, "end", 1.5), (0, 1, "start", 1.0), (0, 1, "end", 2.5),
            (1, 0, "start", 0.25), (1, 0, "end", 1.0)])},
        expected=[(0, 1.25), (1, 0.75)],
    )],
    1667: [dict(
        tables={"Users": (["user_id", "name"], [(2, "bOB"), (1, "aLICE"), (3, "x")])},
        expected=[(1, "Alice"), (2, "Bob"), (3, "X")], ordered=True,
    )],
    1683: [dict(
        tables={"Tweets": (["tweet_id", "content"], [(1, "Short tweet"), (2, "This is longer than fifteen"), (3, "exactly15chars!")])},
        expected=[(2,)],
    )],
    1729: [dict(
        tables={"Followers": (["user_id", "follower_id"], [(0, 1), (1, 0), (2, 0), (2, 1)])},
        expected=[(0, 1), (1, 1), (2, 2)], ordered=True,
    )],
    1731: [dict(
        tables={"Employees": (["employee_id", "name", "reports_to", "age"], [
            (1, "Mia", N, 50), (2, "Noah", 1, 30), (3, "Owen", 1, 35), (4, "Pia", 2, 28), (5, "Quin", N, 40)])},
        expected=[(1, "Mia", 2, 33), (2, "Noah", 1, 28)], ordered=True,
    )],
    1757: [dict(
        tables={"Products": (["product_id", "low_fats", "recyclable"], [(0, "Y", "N"), (1, "Y", "Y"), (2, "N", "Y"), (3, "Y", "Y")])},
        expected=[(1,), (3,)],
    )],
    1789: [dict(
        tables={"Employee": (["employee_id", "department_id", "primary_flag"], [
            (1, 1, "N"), (2, 1, "Y"), (2, 2, "N"), (3, 3, "N"), (4, 2, "N"), (4, 3, "Y"), (4, 4, "N")])},
        expected=[(1, 1), (2, 1), (3, 3), (4, 3)],
    )],
    1907: [dict(
        tables={"Accounts": (["account_id", "income"], [(1, 5000), (2, 60000), (3, 70000), (4, 50000)])},
        expected=[("Low Salary", 1), ("Average Salary", 1), ("High Salary", 2)],
    )],
    1934: [dict(
        tables={
            "Signups": (["user_id", "time_stamp"], [(1, "2020-01-01"), (2, "2020-01-02"), (3, "2020-01-03"), (4, "2020-01-04")]),
            "Confirmations": (["user_id", "time_stamp", "action"], [
                (1, "2021-01-01", "confirmed"), (1, "2021-01-02", "timeout"), (1, "2021-01-03", "timeout"),
                (3, "2021-01-01", "confirmed"), (4, "2021-01-01", "timeout")]),
        },
        expected=[(1, 0.33), (2, 0.0), (3, 1.0), (4, 0.0)],
    )],
    1978: [dict(
        tables={"Employees": (["employee_id", "name", "manager_id", "salary"], [
            (1, "A", N, 50000), (2, "B", 1, 20000), (3, "C", 99, 25000), (4, "D", 98, 40000), (5, "E", 97, 10000)])},
        expected=[(3,), (5,)], ordered=True,
    )],
    2356: [dict(
        tables={"Teacher": (["teacher_id", "subject_id", "dept_id"], [
            (1, 2, 3), (1, 2, 4), (1, 3, 3), (2, 1, 1), (2, 2, 1), (2, 3, 1), (2, 4, 1)])},
        expected=[(1, 2), (2, 4)],
    )],
}
