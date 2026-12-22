# Android (исходный код в разработке)

В среде нет Flutter SDK, Android SDK/Gradle не проверялись; APK не собран. Клиент — нативный Flutter, не WebView, но охватывает только вход/регистрацию и экспериментальное чтение некоторых разделов; остальные экраны и обработка ошибок не соответствуют ТЗ. Виджет-тест написан, но не запускался.

На машине с Flutter и Android SDK создайте недостающую Android-платформу командой `cd android && flutter create --platforms=android .` (не перезаписывайте lib и pubspec), установите `minSdk = 26` в созданном Gradle-файле и добавьте INTERNET permission в AndroidManifest.xml. Затем `flutter pub get`, `flutter test`, `flutter build apk --release --dart-define=API_BASE_URL=https://ВАШ_HTTPS_ДОМЕН`. Домен должен вести к API, и HTTPS обязателен. Инструкции не проверены здесь. APK при успехе: `build/app/outputs/flutter-apk/app-release.apk`.

Для установки проверенной сборки используйте `adb install -r путь/к/app-release.apk` или откройте APK на телефоне, разрешив установку из этого источника. Не устанавливайте непроверенные сборки и не вводите настоящие данные. Никакой APK в этом архиве нет.
