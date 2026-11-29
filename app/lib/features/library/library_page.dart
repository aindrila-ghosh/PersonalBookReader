import 'package:flutter/material.dart';

import '../../core/app_config.dart';

/// Shows the empty library while PDF import is being developed.
class LibraryPage extends StatelessWidget {
  const LibraryPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text(AppConfig.title)),
      body: const Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.menu_book_outlined, size: 48),
            SizedBox(height: 16),
            Text('Your library is empty'),
          ],
        ),
      ),
    );
  }
}
