"""Backend entrypoint for local web app run."""

from app.backend.api import create_app

app = create_app()


def main() -> None:
    app.run(host="127.0.0.1", port=8000, debug=False)


if __name__ == "__main__":
    main()

