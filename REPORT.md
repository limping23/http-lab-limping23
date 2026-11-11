Изменения в файле

Сразу предупреждаю я не умею писать ридми файлы
1) Ускорение работы

до:
````
(python) PS D:\http-lab-limping23> py client.py --requests 200 --concurrency 8     
{
  "url": "http://127.0.0.1:8080/search?q=item",
  "requests": 200,
  "concurrency": 8,
  "timeout_seconds": 10,
  "warmup": 5,
  *"seconds": 45.546,*
  "succeeded": 165,
  "failed": 35,
  "successful_rps": 3.623,
  "completed_rps": 4.391,
  "latency_ms": {
    "mean": 1794.484,
    "p50": 1777.12,
    "p95": 2647.758,
    "p99": 3599.958,
    "max": 3765.589
  },
  "successful_latency_ms": {
    "mean": 1743.768,
    "p50": 1738.684,
    "p95": 2734.189,
    "p99": 3619.794,
    "max": 3765.589
  },
  "errors": {
    *"ConnectionRefusedError": 35*
  }
}
````
### Как мы видим время 200 запросов составило 45 секунд, причем 35 запросов упали :(

после моих геройских преобразований:

````
(python) PS D:\http-lab-limping23> py -m unittest discover -s tests -v
test_catalog_error (test_http.HTTPTest.test_catalog_error) ... ok
test_empty_result (test_http.HTTPTest.test_empty_result) ... ok
test_invalid_queries (test_http.HTTPTest.test_invalid_queries) ... ok
test_load_errors_are_not_successes (test_http.HTTPTest.test_load_errors_are_not_successes) ... ok
test_load_success (test_http.HTTPTest.test_load_success) ... ok
test_not_found (test_http.HTTPTest.test_not_found) ... ok
test_query_decoding (test_http.HTTPTest.test_query_decoding) ... ok
test_search_contract (test_http.HTTPTest.test_search_contract) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.867s
````
### Все тесты прошли!!

````
(python) PS D:\http-lab-limping23> py client.py --requests 200 --concurrency 8
{
  "url": "http://127.0.0.1:8080/search?q=item",
  "requests": 200,
  "concurrency": 8,
  "timeout_seconds": 10,
  "warmup": 5,
  "seconds": 2.994,
  "succeeded": 200,
  "failed": 0,
  "successful_rps": 66.798,
  "completed_rps": 66.798,
  "latency_ms": {
    "mean": 102.354,
    "p50": 72.429,
    "p95": 105.077,
    "p99": 1540.099,
    "max": 1599.732
  },
    "p50": 72.429,
    "p95": 105.077,
    "p99": 1540.099,
    "max": 1599.732
  },
  "errors": {}
}
````

# РАБОТА СЕРВЕРА БЫЛА УСКОРЕНА БОЛЕЕ ЧЕМ В 10 РАЗ!!!! ЭТО ЧУДО!!

### 2. Что я сделал
Во-первых, убрал чтение JSONa при каждом запросе, что и являлось ключевой проблемой. Я создал класс Catalog с функциями 
load (как раз загружает весь каталог (один раз!!)) и перенес туда функцию search, потому что как мне кажется ей там 
самое место. А если серьезно, раз она работает с каталогом, пусть находится в классе каталог. Также в классе есть вспомогательная
функция update, которая была написана потому что падал тест, она для каждого запрсоа проверяет не изменился ли каталог, 
а если изменился, то изменяет его (не ему). 

Во-вторых, переделал поиск совпадений. До этого мы сортировали все совпадения и возвращали первые 10, что очень очень долго
. Теперь же мы используем кучу (хоть где то алгосы пригодились), и храним все совпадения именно там. После чего также возвращаем
первые 10 совпадений

Я знаю, что можно было использовать многопоточность в запросах, но она у меня почему-то только ухудшила время, поэтому я решил не использовать ее.
Еще у меня к сожалению нет линукса поэтому перф файлы я несмог сделать простите. 
Я считаю что 50 запросов менее чем за три секунды - это очень неплохой результат поэтому данных улучшений может быть достаточно. 
