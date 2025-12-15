import functions_framework
import flask

@functions_framework.http
def hello_http(request: flask.Request):
    data = request.get_json(silent=True) or {}
    name = request.args.get("name") or data.get("name") or "world"
    return {"function": "fn-hello", "message": f"hello {name}"}
