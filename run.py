from flaskblog import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

# if __name__ == "__main__":
#     with app.app_context():
#         db.create_all()

  