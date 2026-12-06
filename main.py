import json
import random
import string
from pathlib import Path
from datetime import datetime


class Library:
    database = "Library.json"
    data = {"book":[], "members":[]}


    if Path(database).exists():
        with open(database,'r') as fs:
            content = fs.read().strip()
            if content:
                data = json.loads(content)
    else:
        with open(database,'w') as fs:
            json.dump(data,fs,indent = 4)



    def __generate_id(Prefix = "B"):
        random_id = random.choices(string.ascii_uppercase + string.digits,k=4)
        random_id = "".join(random_id)
        return Prefix + "-" + random_id
    
    @classmethod
    def save_details(cls):
        with open(cls.database,'w') as fs:
            json.dump(cls.data,fs,indent = 4,default = str)
    

    
    def add_books(self):
        title = input("Enter the title of Book:")
        Author_name = input("Write the name of the author:")
        copies = int(input("Enter number of books added:"))
        book = {
            "id" : Library.__generate_id(),
            "title" : title,
            "Author_name" : Author_name,
            "copies" : copies,
            "available_copies" : copies,
            "added_on"   : datetime.now().strftime("%Y-%m-%d %H:%M:%S")   
        }
        Library.data["book"].append(book)
        Library.save_details()
        print("Your book is added succesfully!")
        print(book)

    def list_books(self):
        if not Library.data["book"]:
            print("sorry, No books found")
        else:
            for i in Library.data["book"]:
                print(f"{i['id']:12} {i['title'][:25]:25} {i['Author_name'][:25]:25} {i['available_copies']}/{i['copies']:>3}")
            print()

    def add_members(self):
        name = input("Enter your name: ")
        age = input("Enter your age: ")
        email = input("Enter your email-id:")
        member = {
            "user_id" : Library.__generate_id("M"),
            "name" : name,
            "age" : age,
            "email" : email,
            "Borrowed" : []
        }
        Library.data["members"].append(member)
        Library.save_details()
        print("Member added successfully!")

    def list_members(self):
        if not Library.data["members"]:
            print("sorry no user found")
        else:
            for i in Library.data["members"]:
                print(f"{i['user_id']:20} {i['name'][:25]:25} {i['email'][:30]:20}")
                print("this guy has currently borrowed :")
                print(f"{i['Borrowed']}")

                print()

    def borrow_books(self):
        check = input("enter your user-id: ")
        members = [i for i in Library.data['members'] if i['user_id']==check]
        if not members:
            print("no such user exist")
            return
        member = members[0]

        book_id = input("enter your book-id:")
        books = [j for j in Library.data['book'] if j['id']==book_id]
        if not books:
            print("no such id of book exist")
            return 
        book = books[0]

        if book['available_copies']<=0:
            print("soory no books left")
            return
        borrow_entry = {
            "book_id" : book['id'],
            "title" : book['title'],
            "borrow_on" :datetime.now().strftime("%Y-%m-%d %H:%M:%S")   
        }
        member['Borrowed'].append(borrow_entry)
        book['available_copies'] -= 1
        Library.save_details()

        print("Yor borrow book succesfully")

    def return_book(self):
        check = input("enter your user-id: ")
        person = [i for i in Library.data['members'] if i['user_id']==check]
        if not person:
            print("No such user id exist")
            return
        member = person[0]

        if not member['Borrowed']:
            print("no borrowed books")
            return
        for i,b in enumerate(member['Borrowed'],start =1):
            print(f"{i}.{b['title']} ({b['book_id']})")

        try:
            choice = int(input("enter number to return: "))
            selected = member['Borrowed'].pop(choice-1)
        except Exception as err:
            print("invalid value")

        books = [bk for bk in Library.data['book'] if bk['id']==selected['book_id']]
        if books:
            books[0]['available_copies'] +=1

        Library.save_details()

        

        


user = Library()
while True:
    print("="*50)
    print("LIBRARY MANAGEMENT SYSTEM")
    print("="*50)

    print("1. Add Books")
    print("2. List of Books")
    print("3. Add Members")
    print("4. List of Members")
    print("5. Borrow Books")
    print("6. Return Books")
    print("0. Exit the portal")
    print("-"*50)

    choice = int(input("What task do you want to perform:"))
    if choice == 1:
        user.add_books()
    if choice == 2:
        user.list_books()
    if choice == 3:
        user.add_members()
    if choice == 4:
        user.list_members()
    if choice == 5:
        user.borrow_books()
    if choice == 6:
        user.return_book()
    if choice == 0:
        exit(0)