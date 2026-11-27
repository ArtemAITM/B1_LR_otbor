with open("nto_map.txt", "w") as f:
    f.write(f"# id\tlength\tx\ty\tz\trot_z\trot_y\trot_x\n")
    for i in range(0, 8):
        for j in range(0, 10):
            f.write(f"{10 * i+j}\t0.3\t{float(j)}\t{float(i)}\t0\t0\t0\t0\n")

    f.close()
    