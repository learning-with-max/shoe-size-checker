from check_size import check_size

shoes = open("shoes.txt").read().split()
for handle in shoes:
    print(handle, check_size(handle, "8"))
