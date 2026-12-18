class GPUManager:

    def available(self):

        return True

    def memory_usage(self):

        try:

            import psutil

        except ImportError:

            return 0

        return psutil.virtual_memory().percent
