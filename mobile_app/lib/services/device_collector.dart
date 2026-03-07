import 'dart:io';

import 'package:battery_plus/battery_plus.dart';
import 'package:device_info_plus/device_info_plus.dart';

class DeviceMetrics {
  final String deviceId;
  final String deviceType;
  final String? os;
  final String? osVersion;
  final String? hostname;
  final double? batteryPercent;
  final bool? batteryPlugged;

  const DeviceMetrics({
    required this.deviceId,
    required this.deviceType,
    this.os,
    this.osVersion,
    this.hostname,
    this.batteryPercent,
    this.batteryPlugged,
  });

  Map<String, dynamic> toJson() => {
        'device_id': deviceId,
        'device_type': deviceType,
        if (os != null) 'os': os,
        if (osVersion != null) 'os_version': osVersion,
        if (hostname != null) 'hostname': hostname,
        if (batteryPercent != null) 'battery_percent': batteryPercent,
        if (batteryPlugged != null) 'battery_plugged': batteryPlugged,
      };
}

class DeviceCollector {
  final DeviceInfoPlugin _deviceInfo = DeviceInfoPlugin();
  final Battery _battery = Battery();

  Future<DeviceMetrics> collect() async {
    String deviceId = 'mobile-unknown';
    String? os;
    String? osVersion;
    String? model;

    if (Platform.isAndroid) {
      final info = await _deviceInfo.androidInfo;
      deviceId = 'mobile-${info.id}';
      os = 'Android';
      osVersion = info.version.release;
      model = info.model;
    } else if (Platform.isIOS) {
      final info = await _deviceInfo.iosInfo;
      deviceId = 'mobile-${info.identifierForVendor ?? 'ios'}';
      os = 'iOS';
      osVersion = info.systemVersion;
      model = info.utsname.machine;
    }

    double? batteryLevel;
    bool? batteryPlugged;
    try {
      batteryLevel = (await _battery.batteryLevel).toDouble();
      final state = await _battery.batteryState;
      batteryPlugged = state == BatteryState.charging ||
          state == BatteryState.full;
    } catch (_) {}

    return DeviceMetrics(
      deviceId: deviceId,
      deviceType: 'mobile',
      os: os,
      osVersion: osVersion,
      hostname: model,
      batteryPercent: batteryLevel,
      batteryPlugged: batteryPlugged,
    );
  }
}
