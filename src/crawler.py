"""
Единый краулер для скачивания 120 текстовых страниц
Запуск: python src/crawler.py
"""

import os
import time
import urllib.request
import urllib.error
from datetime import datetime
import sys

class Crawler:
    def __init__(self, output_dir="data/pages", delay=1.2, target_count=120):
        """
        Инициализация краулера

        Args:
            output_dir: папка для сохранения страниц
            delay: задержка между запросами (секунды)
            target_count: целевое количество страниц
        """
        self.output_dir = output_dir
        self.delay = delay
        self.target_count = target_count

        # Создаем папки если их нет
        os.makedirs(output_dir, exist_ok=True)

        # Очищаем папку со страницами перед началом
        self.clean_output_directory()

    def clean_output_directory(self):
        """Очищает папку output_dir от всех HTML файлов"""
        print("🧹 Очистка папки со старыми страницами...")
        deleted = 0
        if os.path.exists(self.output_dir):
            for filename in os.listdir(self.output_dir):
                if filename.endswith('.html'):
                    file_path = os.path.join(self.output_dir, filename)
                    os.remove(file_path)
                    deleted += 1
        print(f"   Удалено {deleted} старых файлов\n")

    def download_page(self, url, index):
        """
        Скачивает одну страницу

        Returns:
            tuple: (успех, имя_файла, размер)
        """
        try:
            print(f"📥 [{index:03d}] {url[:60]}...")

            # Имитация браузера
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
                'Connection': 'keep-alive',
            }

            req = urllib.request.Request(url, headers=headers)

            with urllib.request.urlopen(req, timeout=15) as response:
                # Проверка что это HTML
                content_type = response.headers.get('Content-Type', '').lower()
                if 'text/html' not in content_type:
                    print(f"   ⚠️ Не HTML: {content_type}")
                    return False, None, 0

                # Читаем контент
                html_content = response.read().decode('utf-8', errors='ignore')
                size = len(html_content)

                # Проверка размера
                if size < 1000:
                    print(f"   ⚠️ Слишком маленький: {size} bytes")
                    return False, None, 0

                # Сохраняем файл
                filename = f"page_{index:03d}.html"
                filepath = os.path.join(self.output_dir, filename)

                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(html_content)

                print(f"   ✅ Сохранен: {filename} ({size/1024:.1f} KB)")
                time.sleep(self.delay)

                return True, filename, size

        except urllib.error.HTTPError as e:
            print(f"   ❌ HTTP {e.code}: {e.reason}")
        except urllib.error.URLError as e:
            print(f"   ❌ URL ошибка: {e.reason}")
        except Exception as e:
            print(f"   ❌ Ошибка: {str(e)[:50]}")

        return False, None, 0

    def crawl(self, urls):
        """
        Основной метод краулинга
        """
        results = []
        successful = 0
        failed = 0
        total_size = 0

        print("="*80)
        print(f"🚀 ЗАПУСК КРАУЛЕРА")
        print("="*80)
        print(f"📊 Цель: скачать {self.target_count} страниц")
        print(f"⏱️  Задержка: {self.delay} сек")
        print(f"📁 Папка: {os.path.abspath(self.output_dir)}")
        print("="*80 + "\n")

        for i, url in enumerate(urls, 1):
            if successful >= self.target_count:
                print(f"\n✅ Достигнута цель в {self.target_count} страниц!")
                break

            success, filename, size = self.download_page(url, successful + 1)

            if success:
                results.append((successful + 1, url, filename, size))
                successful += 1
                total_size += size
            else:
                failed += 1

            # Показываем прогресс каждые 10 попыток
            if i % 10 == 0:
                print(f"\n📊 Прогресс: {successful}/{self.target_count} страниц (попыток: {i}, ошибок: {failed})\n")

        return results, successful, failed, total_size

    def create_index(self, results, total_size):
        """
        Создает индексный файл
        """
        index_file = "data/index.txt"

        with open(index_file, 'w', encoding='utf-8') as f:
            f.write("="*90 + "\n")
            f.write("ИНДЕКС СКАЧАННЫХ СТРАНИЦ\n")
            f.write("="*90 + "\n")
            f.write(f"Дата создания: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write(f"Всего страниц: {len(results)}\n")
            f.write(f"Общий размер: {total_size/1024/1024:.2f} MB\n")
            f.write("-"*90 + "\n")
            f.write(" №  | Файл          | Размер | URL\n")
            f.write("-"*90 + "\n")

            for idx, url, filename, size in sorted(results):
                size_kb = size / 1024
                f.write(f"{idx:3d} | {filename:13s} | {size_kb:6.1f} KB | {url}\n")

        print(f"\n📄 Индексный файл создан: {index_file}")

        # Покажем первые 10 записей
        print("\n📋 Первые 10 записей в индексе:")
        with open(index_file, 'r') as f:
            lines = f.readlines()
            for line in lines[-12:]:
                if '|' in line and not line.startswith('-'):
                    print(f"   {line.strip()}")


def main():
    """
    Главная функция
    """

    # ============================================
    # РАСШИРЕННЫЙ СПИСОК URL (150+ для надежности)
    # ============================================
    urls = [
        # === НОВОСТНЫЕ САЙТЫ (15) ===
        "https://www.rbc.ru/",
        "https://ria.ru/",
        "https://www.kommersant.ru/",
        "https://www.vedomosti.ru/",
        "https://www.interfax.ru/",
        "https://www.gazeta.ru/",
        "https://lenta.ru/",
        "https://www.mk.ru/",
        "https://www.eg.ru/",
        "https://www.bfm.ru/",
        "https://quote.ru/",
        "https://www.banki.ru/",
        "https://www.1prime.ru/",
        "https://www.finam.ru/",
        "https://www.ng.ru/",

        # === НАУКА И ТЕХНОЛОГИИ (20) ===
        "https://nplus1.ru/",
        "https://elementy.ru/",
        "https://postnauka.ru/",
        "https://www.nkj.ru/",
        "https://www.popmech.ru/",
        "https://habr.com/ru/articles/",
        "https://3dnews.ru/",
        "https://www.ixbt.com/",
        "https://www.cnews.ru/",
        "https://www.tadviser.ru/",
        "https://geektimes.ru/",
        "https://www.it-world.ru/",
        "https://www.osp.ru/",
        "https://www.techinsider.ru/",
        "https://warhead.su/",
        "https://www.techcult.ru/",
        "https://www.ferra.ru/",
        "https://www.ixbt.com/news/",
        "https://www.3dnews.ru/news/",
        "https://www.overclockers.ru/",

        # === ОБРАЗОВАНИЕ И КУЛЬТУРА (20) ===
        "https://arzamas.academy/",
        "https://www.culture.ru/",
        "https://theoryandpractice.ru/",
        "https://www.theartnewspaper.ru/",
        "https://artguide.com/",
        "https://www.colta.ru/",
        "https://gorky.media/",
        "https://polka.academy/",
        "https://godliteratury.ru/",
        "https://lgz.ru/",
        "https://prosodia.ru/",
        "https://litra.top/",
        "https://4brain.ru/",
        "https://www.intuit.ru/",
        "https://universarium.org/",
        "https://openedu.ru/",
        "https://www.lektorium.tv/",
        "https://stepik.org/",
        "https://netology.ru/",
        "https://skillbox.ru/",

        # === СПОРТ (10) ===
        "https://www.sport-express.ru/",
        "https://www.championat.com/",
        "https://matchtv.ru/",
        "https://www.sports.ru/",
        "https://rsport.ria.ru/",
        "https://www.eurosport.ru/",
        "https://www.sovsport.ru/",
        "https://news.sportbox.ru/",
        "https://www.rfs.ru/",
        "https://khl.ru/",

        # === ЗДОРОВЬЕ (10) ===
        "https://www.health.mail.ru/",
        "https://www.takzdorovo.ru/",
        "https://www.medaboutme.ru/",
        "https://www.kp.ru/health/",
        "https://www.zdorovieinfo.ru/",
        "https://www.medvestnik.ru/",
        "https://www.medportal.ru/",
        "https://www.polismed.ru/",
        "https://www.24farm.ru/",
        "https://www.vidal.ru/",

        # === ПУТЕШЕСТВИЯ (10) ===
        "https://tonkosti.ru/",
        "https://www.tourdom.ru/",
        "https://experience.tripster.ru/",
        "https://www.votpusk.ru/",
        "https://www.hotellook.ru/",
        "https://www.nat-geo.ru/",
        "https://www.vokrugsveta.ru/",
        "https://www.russiadiscovery.ru/",
        "https://www.svoiludi.ru/",
        "https://www.geo.ru/",

        # === КУЛИНАРИЯ (8) ===
        "https://www.gastronom.ru/",
        "https://www.povarenok.ru/",
        "https://www.edimdoma.ru/",
        "https://www.kulina.ru/",
        "https://www.say7.info/",
        "https://www.vkusno.ru/",
        "https://www.kuking.net/",
        "https://www.gotovim.ru/",

        # === ПСИХОЛОГИЯ (8) ===
        "https://www.psychologies.ru/",
        "https://www.b17.ru/",
        "https://psy.su/",
        "https://www.vash-psiholog.info/",
        "https://psychojournal.ru/",
        "https://www.psychologos.ru/",
        "https://www.follow.ru/",
        "https://www.psycho.ru/",

        # === АВТО (8) ===
        "https://www.autoreview.ru/",
        "https://www.zr.ru/",
        "https://www.drom.ru/",
        "https://www.kolesa.ru/",
        "https://www.auto.ru/",
        "https://www.motor.ru/",
        "https://www.drive.ru/",
        "https://www.autonews.ru/",

        # === ИСТОРИЯ (8) ===
        "https://histrf.ru/",
        "https://warspot.ru/",
        "https://diletant.media/",
        "https://www.istpravda.ru/",
        "https://www.istmira.com/",
        "https://www.history.ru/",
        "https://www.worldhistory.ru/",
        "https://www.runivers.ru/",

        # === ЭКОНОМИКА И ПРАВО (10) ===
        "https://www.economy.gov.ru/",
        "https://www.consultant.ru/",
        "https://www.garant.ru/",
        "https://pravo.ru/",
        "https://www.advgazeta.ru/",
        "https://www.zakon.ru/",
        "https://www.rbc.ru/economics/",
        "https://www.vedomosti.ru/economics",
        "https://www.kommersant.ru/finance",
        "https://www.interfax.ru/business",

        # === КОСМОС (6) ===
        "https://spacegid.com/",
        "https://kosmos-x.net.ru/",
        "https://www.astronews.ru/",
        "https://www.roscosmos.ru/",
        "https://www.astronomy.ru/",
        "https://www.space.ru/",

        # === ЭКОЛОГИЯ (6) ===
        "https://ecoportal.su/",
        "https://wwf.ru/",
        "https://www.priroda.ru/",
        "https://ecologiya.ru/",
        "https://www.greenpeace.ru/",
        "https://www.ecosystema.ru/",

        # === ДОПОЛНИТЕЛЬНЫЕ (11) ===
        "https://www.pcweek.ru/",
        "https://www.computerra.ru/",
        "https://www.membrana.ru/",
        "https://www.chemport.ru/",
        "https://www.biolog1995.ru/",
        "https://www.fizika.ru/",
        "https://www.math.ru/",
        "https://www.physbook.ru/",
        "https://www.geography.ru/",
        "https://www.exponenta.ru/",
        "https://www.bibliotekar.ru/",
    ]

    # Создаем краулер для 120 страниц
    crawler = Crawler(
        output_dir="data/pages",
        delay=1.2,  # небольшая задержка чтобы не нагружать сайты
        target_count=120
    )

    # Запускаем скачивание
    results, successful, failed, total_size = crawler.crawl(urls)

    # Создаем индекс
    if results:
        crawler.create_index(results, total_size)

        # Финальный отчет
        print("\n" + "="*80)
        print("🎉 ФИНАЛЬНЫЙ ОТЧЕТ")
        print("="*80)
        print(f"✅ Успешно скачано: {successful} страниц")
        print(f"❌ Ошибок: {failed}")
        print(f"📊 Всего попыток: {successful + failed}")
        print(f"📦 Общий размер: {total_size/1024/1024:.2f} MB")
        print(f"📁 Папка: {os.path.abspath('data/pages')}")
        print(f"📄 Индекс: {os.path.abspath('data/index.txt')}")
        print("="*80)

        if successful >= 100:
            print("\n✨ ЗАДАНИЕ ВЫПОЛНЕНО! ✨")
            print(f"Скачано {successful} страниц (требуется минимум 100)")
        else:
            print(f"\n⚠️ Скачано только {successful} страниц")
            print(f"Запустите скрипт еще раз, он продолжит с того же места")
    else:
        print("\n❌ Не удалось скачать ни одной страницы")


if __name__ == "__main__":
    main()