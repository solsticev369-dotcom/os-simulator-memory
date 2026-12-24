class MemorySimulator:
    def __init__(self, total_size):
        self.total_size = total_size
        # Блок бүр: {'start': эхлэл, 'size': хэмжээ, 'process': нэр эсвэл None}
        self.blocks = [{'start': 0, 'size': total_size, 'process': None}]

    def print_status(self, action_text):
        print(f"\n[{action_text}]")
        # Санах ойн зураглал
        map_str = "Зураглал: "
        free_list = []
        for b in self.blocks:
            if b['process']:
                map_str += f"| {b['process']} ({b['size']}KB) "
            else:
                map_str += f"| Сул ({b['size']}KB) "
                free_list.append(f"[Эхлэл: {b['start']}, Хэмжээ: {b['size']}KB]")
        print(map_str + "|")
        print("Сул зайн жагсаалт:", ", ".join(free_list) if free_list else "Байхгүй")

    def merge_free_blocks(self):
        # Зэрэгцээ орших сул зайнуудыг нэгтгэх
        i = 0
        while i < len(self.blocks) - 1:
            if self.blocks[i]['process'] is None and self.blocks[i+1]['process'] is None:
                self.blocks[i]['size'] += self.blocks[i+1]['size']
                self.blocks.pop(i+1)
            else:
                i += 1

    # 1. Ачаалах үйлдэл (First, Best, Worst-Fit)
    def allocate(self, process_name, size, strategy="first"):
        if size <= 0:
            print(f"[АЛДАА]: {process_name} процессийн хэмжээ 0-ээс их байх ёстой!")
            return False

        # Аль хэдийн ийм нэртэй процесс байгаа эсэхийг шалгах
        for b in self.blocks:
            if b['process'] == process_name:
                print(f"[АЛДАА]: {process_name} процесс аль хэдийн санах ойд байна!")
                return False

        target_idx = -1
        if strategy == "first":
            for i, b in enumerate(self.blocks):
                if b['process'] is None and b['size'] >= size:
                    target_idx = i
                    break
        elif strategy == "best":
            min_diff = float('inf')
            for i, b in enumerate(self.blocks):
                if b['process'] is None and b['size'] >= size:
                    if b['size'] - size < min_diff:
                        min_diff = b['size'] - size
                        target_idx = i
        elif strategy == "worst":
            max_size = -1
            for i, b in enumerate(self.blocks):
                if b['process'] is None and b['size'] >= size:
                    if b['size'] > max_size:
                        max_size = b['size']
                        target_idx = i

        if target_idx == -1:
            print(f"\n[БҮТЭЛГҮЙ]: {process_name} ({size}KB)-д хүрэлцэхүйц сул зай олдсонгүй ({strategy.upper()}-FIT).")
            return False

        chosen = self.blocks[target_idx]
        remaining = chosen['size'] - size
        new_allocated = {'start': chosen['start'], 'size': size, 'process': process_name}

        if remaining > 0:
            new_free = {'start': chosen['start'] + size, 'size': remaining, 'process': None}
            self.blocks[target_idx] = new_allocated
            self.blocks.insert(target_idx + 1, new_free)
        else:
            self.blocks[target_idx] = new_allocated

        self.print_status(f"Ачаалав: {process_name} ({size}KB) -> {strategy.upper()}-FIT")
        return True

    # 2. Чөлөөлөх үйлдэл
    def deallocate(self, process_name):
        found = False
        for b in self.blocks:
            if b['process'] == process_name:
                b['process'] = None
                found = True
                break
        if not found:
            print(f"\n[АЛДАА]: Чөлөөлөх '{process_name}' процесс санах ойд олдсонгүй!")
            return
        self.merge_free_blocks()
        self.print_status(f"Чөлөөлөв: {process_name}")

    # 3. Нэмэлт боломж: Нягтруулалт (Compaction)
    def compact(self):
        allocated_blocks = [b for b in self.blocks if b['process'] is not None]
        total_free = sum(b['size'] for b in self.blocks if b['process'] is None)

        new_blocks = []
        current_start = 0
        for b in allocated_blocks:
            new_blocks.append({'start': current_start, 'size': b['size'], 'process': b['process']})
            current_start += b['size']

        if total_free > 0:
            new_blocks.append({'start': current_start, 'size': total_free, 'process': None})

        self.blocks = new_blocks
        self.print_status("НЯГТРУУЛАЛТ ХИЙГДЛЭЭ (Compaction)")


def run_simulation():
    try:
        total_mem = int(input("Нийт санах ойн хэмжээг оруулна уу (KB, жнь: 100): "))
        if total_mem <= 0:
            raise ValueError("Санах ойн хэмжээ 0-ээс их байх ёстой!")

        strategy = input("Алгоритм сонгоно уу (first / best / worst): ").strip().lower()
        if strategy not in ["first", "best", "worst"]:
            raise ValueError("Зөвхөн first, best, эсвэл worst гэж бичнэ үү!")

        sim = MemorySimulator(total_mem)
        sim.print_status("Эхлэл")

        print("\nКомандууд:")
        print("  alloc <нэр> <хэмжээ>  (жнь: alloc P1 30)")
        print("  free <нэр>            (жнь: free P1)")
        print("  compact               (сул зайг нэгтгэх)")
        print("  exit                  (дуусгах)")

        while True:
            cmd = input("\nКоманд > ").strip().split()
            if not cmd:
                continue
            action = cmd[0].lower()

            if action == "exit":
                print("Симулятор дууслаа.")
                break
            elif action == "alloc":
                if len(cmd) != 3:
                    print("[АЛДАА]: Формат буруу! Жишээ: alloc P1 25")
                    continue
                sim.allocate(cmd[1], int(cmd[2]), strategy)
            elif action == "free":
                if len(cmd) != 2:
                    print("[АЛДАА]: Формат буруу! Жишээ: free P1")
                    continue
                sim.deallocate(cmd[1])
            elif action == "compact":
                sim.compact()
            else:
                print("[АЛДАА]: Тодорхойгүй команд!")

    except ValueError as e:
        print(f"\n[ОРОЛТЫН АЛДАА]: {e}")


if __name__ == "__main__":
    run_simulation()
