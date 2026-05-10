import json
import time
import datetime
from ping3 import ping


class NetworkScanner:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.targets = self.config['targets']
        self.interval = self.config['check_interval']
        # Новые счетчики для статистики
        self.total_checks = 0
        self.failed_checks = 0

    def log_issue(self, target_name, ip):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("report.txt", "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] ALARM: {target_name} ({ip}) brak odpowiedzi!\n")

    def run(self):
        print(f"Uruchomienie monitorowania... Interwał: {self.interval} sek.")
        print("Naciśnij Ctrl+C, aby zatrzymać i zobaczyć statystyki.\n")
        try:
            while True:
                for target in self.targets:
                    self.total_checks += 1
                    delay = ping(target['ip'], timeout=2)

                    if delay is not None:
                        ms = round(delay * 1000, 2)
                        print(f"[OK] {target['name']} ({target['ip']}): {ms}ms")
                    else:
                        self.failed_checks += 1
                        print(f"[BŁĄD] {target['name']} ({target['ip']}) - OFFLINE!")
                        self.log_issue(target['name'], target['ip'])

                print("-" * 40)
                time.sleep(self.interval)
        except KeyboardInterrupt:
            self.show_statistics()

    def show_statistics(self):
        success_rate = 0
        if self.total_checks > 0:
            success_rate = round(((self.total_checks - self.failed_checks) / self.total_checks) * 100, 2)

        print("\n" + "=" * 30)
        print(" PODSUMOWANIE SESJI ")
        print("=" * 30)
        print(f"Wszystkie próby:   {self.total_checks}")
        print(f"Udane połączenia: {self.total_checks - self.failed_checks}")
        print(f"Błędy (OFFLINE):  {self.failed_checks}")
        print(f"Skuteczność:      {success_rate}%")
        print("=" * 30)
        print("Monitorowanie zakończone.")


if __name__ == "__main__":
    scanner = NetworkScanner("config.json")
    scanner.run()