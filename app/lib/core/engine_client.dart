/// Describes how the client checks whether its companion engine is healthy.
abstract interface class EngineClient {
  Future<bool> checkHealth();
}
