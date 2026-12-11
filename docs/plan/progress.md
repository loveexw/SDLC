# Ход реализации проекта SecureBooking по плану v3

Обновлено: 05.12.2026 (ветка `lab6`). Подготовил Аксак В. С., гр. 434701.

| Итерация | Задача | Классы / модули | Требования | Статус |
| :-: | --- | --- | --- | :-: |
| 1 (ЛР № 5) | Валидация диапазона слота (`BR-01`) и проверка лимита 5 броней (`BR-02`) | `SlotValidator`, `BookingService` | `BR-01`, `BR-02`, `UC-02`, `UC-03` | Выполнено |
| 1 (ЛР № 5) | Транзакционная проверка конфликтов и расчёт ближайших слотов | `BookingService`, `BookingRepository` | `BR-03`, `UC-06` | Выполнено |
| 2 (ЛР № 6) | Реализация доменной сущности `Booking` с пятисостоятельным автоматом и правилом отмены за 1 ч | `Booking`, `BookingStatus`, `SlotValidator` | `BR-04`, `BR-05`, `UC-07` | Выполнено |
| 2 (ЛР № 6) | Адаптер криптосервиса `VaultCryptoService` (AES-256-GCM) и откат транзакции при сбое KMS | `CryptoService`, `VaultCryptoService`, `KmsVaultClient` | `NFR-01`, `NFR-04`, `UC-04` | Выполнено |
| 2 (ЛР № 6) | Веб-контроллер `BookingController` и обработчик исключений `BookingExceptionHandler` (`409 Conflict`) | `BookingController`, `BookingExceptionHandler` | `BR-03`, `NFR-05`, `UC-02`, `UC-03` | Выполнено |
| 2 (ЛР № 6) | Служба атомарного аудита `AuditLogService` и миграции Flyway `V1__init.sql` | `AuditLogService`, `V1__init.sql` | `NFR-02`, `UC-05` | Выполнено |
| 2 (ЛР № 6) | Модульные и интеграционные тесты подсистемы бронирования и шифрования | `BookingServiceTest`, `SlotValidatorTest`, `VaultCryptoServiceTest`, `BookingControllerWebTest` | `NFR-03`, `NFR-06` | Выполнено |
