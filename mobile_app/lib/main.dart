import 'package:flutter/material.dart';
import 'ui/home_page.dart';

void main() {
  runApp(const PerformanceRecommenderApp());
}

class PerformanceRecommenderApp extends StatelessWidget {
  const PerformanceRecommenderApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Performance Recommender',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}
