Feature: Pengujian fitur utama IMDB
  Scenario: User mencari film di IMDB
    Given pengguna membuka halaman utama IMDB
    When pengguna mencari film "The Piano Teacher"
    Then hasil pencarian menampilkan film yang berjudul "The Piano Teacher"

  Scenario: User membuka trailer film
    Given pengguna sudah berada di halaman hasil pencarian "The Piano Teacher"
    When pengguna mengklik film pertama
    And pengguna membuka tab trailer
    Then trailer film muncul di layar
