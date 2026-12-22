import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;

// A real HTTPS URL must be supplied for an actual device; no embedded credentials.
const apiBase = String.fromEnvironment('API_BASE_URL', defaultValue: '');
const storage = FlutterSecureStorage();
void main() => runApp(const PlayEarn());

class PlayEarn extends StatelessWidget {
  const PlayEarn({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'PlayEarn', theme: ThemeData(colorSchemeSeed: Colors.green, useMaterial3: true),
    darkTheme: ThemeData(colorSchemeSeed: Colors.green, brightness: Brightness.dark, useMaterial3: true),
    home: const Home(),
  );
}

class Home extends StatefulWidget {
  const Home({super.key});
  @override State<Home> createState() => _HomeState();
}
class _HomeState extends State<Home> {
  final email = TextEditingController(), password = TextEditingController();
  String? token;
  String message = '';
  bool busy = false;
  int tab = 0;
  dynamic data;
  @override void initState() { super.initState(); storage.read(key: 'access_token').then((v) { if (mounted) setState(() => token = v); }); }
  @override void dispose() { email.dispose(); password.dispose(); super.dispose(); }
  Future<dynamic> call(String path, {Map<String, dynamic>? body}) async {
    if (!apiBase.startsWith('https://')) throw Exception('Укажите HTTPS API_BASE_URL при сборке');
    final uri = Uri.parse('$apiBase/api/v1$path');
    final headers = {'Content-Type':'application/json', if (token != null) 'Authorization':'Bearer $token'};
    final response = body == null ? await http.get(uri, headers: headers).timeout(const Duration(seconds: 15)) : await http.post(uri, headers: headers, body: jsonEncode(body)).timeout(const Duration(seconds: 15));
    if (response.statusCode >= 400) throw Exception('Ошибка сервера: ${response.statusCode}');
    return jsonDecode(response.body);
  }
  Future<void> auth(bool register) async {
    setState(() { busy = true; message = ''; });
    try {
      final result = await call(register ? '/auth/register' : '/auth/login', body: {'email': email.text, 'password': password.text});
      if (register) { message = 'Аккаунт создан. Войдите; подтверждение email ещё не реализовано.'; }
      else { token = result['access_token']; await storage.write(key: 'access_token', value: token); }
    } catch (e) { message = 'Не удалось выполнить запрос. Проверьте настройки и интернет: $e'; }
    if (mounted) setState(() => busy = false);
  }
  Future<void> load(int index) async {
    setState(() { tab = index; busy = true; message = ''; data = null; });
    try { data = await call(['/users/me', '/tasks', '/finance/wallet', '/referrals/me', '/notifications'][index]); }
    catch (e) { message = 'Не удалось загрузить данные: $e'; }
    if (mounted) setState(() => busy = false);
  }
  @override Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('PlayEarn'), actions: [if (token != null) IconButton(onPressed: () async { await storage.deleteAll(); setState(() { token = null; data = null; }); }, icon: const Icon(Icons.logout))]),
    body: SafeArea(child: SingleChildScrollView(padding: const EdgeInsets.all(20), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (apiBase.isEmpty) const Text('Укажите API_BASE_URL при сборке. Проект находится в разработке.'),
      if (token == null) ...[
        TextField(controller: email, keyboardType: TextInputType.emailAddress, decoration: const InputDecoration(labelText: 'Email')),
        TextField(controller: password, obscureText: true, decoration: const InputDecoration(labelText: 'Пароль')),
        const SizedBox(height: 20), FilledButton(onPressed: busy ? null : () => auth(false), child: const Text('Войти')),
        OutlinedButton(onPressed: busy ? null : () => auth(true), child: const Text('Регистрация')),
      ] else ...[
        const Text('Интеграции и финансовые операции пока недоступны.'),
        FilledButton(onPressed: busy ? null : () => load(tab), child: const Text('Обновить')),
        if (data != null) SelectableText(const JsonEncoder.withIndent('  ').convert(data)),
      ],
      if (busy) const Center(child: CircularProgressIndicator()),
      if (message.isNotEmpty) Text(message),
    ]))),
    bottomNavigationBar: token == null ? null : NavigationBar(selectedIndex: tab, onDestinationSelected: load, destinations: const [
      NavigationDestination(icon: Icon(Icons.home_outlined), label:'Главная'), NavigationDestination(icon: Icon(Icons.list), label:'Задания'), NavigationDestination(icon: Icon(Icons.wallet), label:'Баланс'), NavigationDestination(icon: Icon(Icons.people), label:'Рефералы'), NavigationDestination(icon: Icon(Icons.notifications), label:'Уведомления')]),
  );
}
