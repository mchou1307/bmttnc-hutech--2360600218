import base64


def main():
    try:
        with open("data.txt", "r", encoding="utf-8") as file:
            encoded_string = file.read().strip()
        decoded_string = base64.b64decode(encoded_string).decode("utf-8")
        print("Chuỗi sau khi giải mã:", decoded_string)
    except Exception as exc:
        print("Lỗi:", exc)


if __name__ == "__main__":
    main()