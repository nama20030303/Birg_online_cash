import 'package:flutter_test/flutter_test.dart';
import 'package:playearn/main.dart';
void main() {
  testWidgets('shows sign in', (tester) async {
    await tester.pumpWidget(const PlayEarn());
    expect(find.text('Войти'), findsOneWidget);
  });
}
