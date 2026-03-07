import 'dart:convert';
import 'package:http/http.dart' as http;
import 'device_collector.dart';

class Recommendation {
  final String category;
  final String severity;
  final String title;
  final String description;

  const Recommendation({
    required this.category,
    required this.severity,
    required this.title,
    required this.description,
  });

  factory Recommendation.fromJson(Map<String, dynamic> json) => Recommendation(
        category: json['category'] as String,
        severity: json['severity'] as String,
        title: json['title'] as String,
        description: json['description'] as String,
      );
}

class ApiClient {
  final String baseUrl;
  final String apiToken;

  const ApiClient({
    required this.baseUrl,
    required this.apiToken,
  });

  Future<List<Recommendation>> submitMetrics(DeviceMetrics metrics) async {
    final uri = Uri.parse('$baseUrl/api/metrics');
    final response = await http.post(
      uri,
      headers: {
        'Content-Type': 'application/json',
        'X-API-Token': apiToken,
      },
      body: jsonEncode(metrics.toJson()),
    );

    if (response.statusCode == 201 || response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body) as List<dynamic>;
      return data
          .map((e) => Recommendation.fromJson(e as Map<String, dynamic>))
          .toList();
    } else {
      throw Exception('Failed to submit metrics: ${response.statusCode}');
    }
  }
}
