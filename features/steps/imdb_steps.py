from behave import given, when, then
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

@given('pengguna membuka halaman utama IMDB')
def step_open_home(context):
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    service = Service(ChromeDriverManager().install())
    context.driver = webdriver.Chrome(service=service, options=options)
    context.wait = WebDriverWait(context.driver, 15)
    context.driver.get("https://www.imdb.com")
    time.sleep(2)

@when('pengguna mencari film "{movie_name}"')
def step_search_movie(context, movie_name):
    try:
        search_box = context.wait.until(EC.element_to_be_clickable((By.ID, "suggestion-search")))
        search_box.clear()
        search_box.send_keys(movie_name)
        time.sleep(2)
        search_box.send_keys(Keys.RETURN)
        time.sleep(3)
        print(f"✅ Berhasil mencari film: {movie_name}")
    except Exception as e:
        print(f"❌ Gagal mencari film: {e}")
        raise

@then('hasil pencarian menampilkan film yang berjudul "{movie_name}"')
def step_verify_search(context, movie_name):
    try:
        results = context.wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".ipc-metadata-list-summary-item__t"))
        )
        
        found = False
        for result in results:
            if movie_name.lower() in result.text.lower():
                found = True
                print(f"✅ Film ditemukan: {result.text}")
                break
                
        assert found, f"Expected {movie_name} in results"
        print(f"✅ Hasil pencarian menampilkan film: {movie_name}")
        
    except Exception as e:
        print(f"❌ Gagal memverifikasi hasil pencarian: {e}")
        raise

@given('pengguna sudah berada di halaman hasil pencarian "{movie_name}"')
def step_on_search_results(context, movie_name):
    context.execute_steps(f'''
        Given pengguna membuka halaman utama IMDB
        When pengguna mencari film "{movie_name}"
        Then hasil pencarian menampilkan film yang berjudul "{movie_name}"
    ''')

@when('pengguna mengklik film pertama')
def step_click_first_movie(context):
    try:
        first_result = context.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".ipc-metadata-list-summary-item__t"))
        )
        first_result.click()
        print("✅ Berhasil mengklik film pertama")
        time.sleep(4)
    except Exception as e:
        print(f"❌ Gagal mengklik film pertama: {e}")
        raise

@when('pengguna membuka tab trailer')
def step_open_trailer(context):
    try:
        print("🎬 Mencoba membuka trailer...")
        
        # DAPATKAN URL HALAMAN FILM SEKARANG
        current_url = context.driver.current_url
        print(f"🌐 Current URL: {current_url}")
        
        # EKSTRAK ID FILM DARI URL
        # URL format: https://www.imdb.com/title/tt1234567/
        if "/title/" in current_url:
            title_id = current_url.split("/title/")[1].split("/")[0]
            print(f"🎯 Title ID: {title_id}")
            
            # BUAT URL TRAILER LANGSUNG
            trailer_url = f"https://www.imdb.com/title/{title_id}/videogallery/"
            print(f"🚀 Membuka trailer URL: {trailer_url}")
            
            # BUKA URL TRAILER LANGSUNG
            context.driver.get(trailer_url)
            time.sleep(3)
            
            # SEKARANG KLIK TRAILER PERTAMA
            trailer_links = context.driver.find_elements(By.XPATH, "//a[contains(@href, '/video/')]")
            print(f"📹 Ditemukan {len(trailer_links)} video links")
            
            if trailer_links:
                # Cari yang ada text "Trailer"
                for link in trailer_links:
                    if "Trailer" in link.text:
                        print("✅ Menemukan trailer, mengklik...")
                        link.click()
                        time.sleep(5)
                        return
                
                # Jika tidak ada yang bertuliskan "Trailer", klik yang pertama
                print("⏩ Klik video pertama...")
                trailer_links[0].click()
                time.sleep(5)
                return
            else:
                raise Exception("Tidak ada video links yang ditemukan")
        else:
            raise Exception("Bukan halaman detail film")
            
    except Exception as e:
        print(f"❌ Gagal membuka trailer: {e}")
        
        # FALLBACK: COBA CARI DI HALAMAN UTAMA FILM
        print("🔄 Fallback: cari trailer di halaman utama...")
        context.driver.back()
        time.sleep(3)
        
        # Scroll dan cari trailer
        context.driver.execute_script("window.scrollTo(0, 1000);")
        time.sleep(2)
        
        # Cari semua elemen yang mungkin trailer
        elements_to_try = [
            "//button[contains(@aria-label, 'play')]",
            "//a[contains(@href, '/video/')]",
            "//div[contains(@class, 'video')]",
            "//*[contains(text(), 'Trailer')]",
            "//*[contains(text(), 'Play trailer')]"
        ]
        
        for xpath in elements_to_try:
            try:
                elements = context.driver.find_elements(By.XPATH, xpath)
                print(f"🔍 XPath {xpath}: {len(elements)} elements")
                
                if elements:
                    elements[0].click()
                    print(f"✅ Berhasil klik dengan: {xpath}")
                    time.sleep(5)
                    return
            except:
                continue
        
        raise Exception("Semua method gagal")

@then('trailer film muncul di layar')
def step_verify_trailer(context):
    try:
        # Tunggu dan verifikasi video player
        print("🔍 Verifikasi video player...")
        
        # Cek URL untuk memastikan kita di halaman video
        current_url = context.driver.current_url
        print(f"🌐 Video page URL: {current_url}")
        
        if "/video/" in current_url:
            print("✅ Berada di halaman video!")
        
        # Tunggu video element
        video_element = WebDriverWait(context.driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "video"))
        )
        print("✅ Video element ditemukan!")
        
        # Cek jika video bisa diputar
        try:
            is_playing = context.driver.execute_script("return !arguments[0].paused;", video_element)
            if is_playing:
                print("▶️ Video sedang diputar!")
            else:
                print("⏸️ Video dimuat, klik play...")
                context.driver.execute_script("arguments[0].play();", video_element)
        except:
            print("📺 Video player siap")
            
        time.sleep(3)
        
    except Exception as e:
        print(f"❌ Gagal verifikasi trailer: {e}")
        
        # Coba cek iframe sebagai fallback
        try:
            iframe = context.driver.find_element(By.TAG_NAME, "iframe")
            print("✅ Video iframe ditemukan")
        except:
            print("❌ Tidak ada video atau iframe yang ditemukan")
            context.driver.save_screenshot("no_video.png")
        raise

def after_scenario(context, scenario):
    if hasattr(context, 'driver'):
        context.driver.quit()