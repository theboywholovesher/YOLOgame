import multiprocessing

da = multiprocessing.Queue(maxsize=10)
da.put(1)
da.put(2)
da.put(3)

for i in range(10):
    print(da[-1])