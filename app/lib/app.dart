import 'package:flutter/material.dart';

import 'core/app_config.dart';
import 'features/library/library_page.dart';

/// Sets up the app theme and opens the library.
class BookReaderApp extends StatelessWidget {
  const BookReaderApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: AppConfig.title,
      theme: ThemeData(colorSchemeSeed: const Color(0xFF315B4A)),
      home: const LibraryPage(),
    );
  }
}
