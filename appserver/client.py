import requests

url = "http://127.0.0.1:5000"

response = requests.post(url + "/hello")

rid = response.text

print("Mon ID est :", rid+"\n")

response = requests.post(url + "/start", data={"rid": rid})

print("Nombre de mouvements :", response.text+"\n")

response = requests.post(url + "/step", data={"rid": rid, "col": "R", "arm": "ALU+ARU", "exp": "XNG"})


print("Points obtenus :", response.text)


response = requests.post(url + "/step", data={"rid": rid, "col": "P", "arm": "ALU+ALB", "exp": "XNT"})


print("Points obtenus :", response.text)

response = requests.get(url + "/score", params={"rid": rid})


print("SCORE:", response.text)