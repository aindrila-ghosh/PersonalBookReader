import 'package:flutter_test/flutter_test.dart';
import 'package:personal_book_reader/app.dart';

void main() {
  // Check that the app opens directly to the library.
  testWidgets('shows the empty library on launch', (tester) async {
    await tester.pumpWidget(const BookReaderApp());

    expect(find.text('Personal Book Reader'), findsOneWidget);
    expect(find.text('Your library is empty'), findsOneWidget);
  });
}
