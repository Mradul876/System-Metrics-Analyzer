import 'dart:async';

import 'package:flutter/material.dart';

import '../services/api_client.dart';
import '../services/device_collector.dart';

const _kApiUrl = String.fromEnvironment('API_URL', defaultValue: 'http://10.0.2.2:8000');
const _kApiToken = String.fromEnvironment('API_TOKEN', defaultValue: 'changeme-secret');

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final _collector = DeviceCollector();
  final _client = ApiClient(baseUrl: _kApiUrl, apiToken: _kApiToken);

  DeviceMetrics? _metrics;
  List<Recommendation> _recommendations = [];
  bool _loading = false;
  String? _error;
  Timer? _autoRefreshTimer;
  bool _autoRefresh = false;

  @override
  void dispose() {
    _autoRefreshTimer?.cancel();
    super.dispose();
  }

  Future<void> _collectAndSend() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final metrics = await _collector.collect();
      final recs = await _client.submitMetrics(metrics);
      setState(() {
        _metrics = metrics;
        _recommendations = recs;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
      });
    } finally {
      setState(() => _loading = false);
    }
  }

  void _toggleAutoRefresh(bool value) {
    setState(() => _autoRefresh = value);
    _autoRefreshTimer?.cancel();
    if (value) {
      _autoRefreshTimer = Timer.periodic(
        const Duration(seconds: 60),
        (_) => _collectAndSend(),
      );
    }
  }

  Color _severityColor(String severity) {
    switch (severity) {
      case 'critical':
        return Colors.red;
      case 'warning':
        return Colors.orange;
      default:
        return Colors.blue;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Performance Recommender'),
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        actions: [
          Row(
            children: [
              const Text('Auto'),
              Switch(value: _autoRefresh, onChanged: _toggleAutoRefresh),
            ],
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Device info card
            if (_metrics != null)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('Device Info',
                          style: Theme.of(context).textTheme.titleMedium),
                      const SizedBox(height: 8),
                      Text('ID: ${_metrics!.deviceId}'),
                      Text('OS: ${_metrics!.os ?? 'Unknown'} ${_metrics!.osVersion ?? ''}'),
                      Text('Model: ${_metrics!.hostname ?? 'Unknown'}'),
                      if (_metrics!.batteryPercent != null)
                        Text(
                          'Battery: ${_metrics!.batteryPercent!.toStringAsFixed(0)}%'
                          '${_metrics!.batteryPlugged == true ? ' (Charging)' : ''}',
                        ),
                    ],
                  ),
                ),
              ),

            const SizedBox(height: 16),

            ElevatedButton.icon(
              onPressed: _loading ? null : _collectAndSend,
              icon: _loading
                  ? const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.send),
              label: Text(_loading ? 'Sending…' : 'Collect & Send'),
            ),

            if (_error != null) ...[
              const SizedBox(height: 12),
              Card(
                color: Colors.red.shade50,
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Text(
                    _error!,
                    style: TextStyle(color: Colors.red.shade800),
                  ),
                ),
              ),
            ],

            if (_recommendations.isNotEmpty) ...[
              const SizedBox(height: 16),
              Text('Recommendations',
                  style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 8),
              ..._recommendations.map(
                (rec) => Card(
                  margin: const EdgeInsets.only(bottom: 8),
                  child: ListTile(
                    leading: CircleAvatar(
                      backgroundColor: _severityColor(rec.severity),
                      radius: 10,
                    ),
                    title: Text(rec.title),
                    subtitle: Text(rec.description),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
