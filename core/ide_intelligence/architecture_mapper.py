class ArchitectureMapper:

    def map(

        self,

        files
    ):

        architecture = {

            "core": [],

            "tests": [],

            "builders": [],

            "agents": []
        }

        for file in files:

            lower = file.lower()

            if "core" in lower:

                architecture["core"].append(
                    file
                )

            if "test" in lower:

                architecture["tests"].append(
                    file
                )

            if "build" in lower:

                architecture["builders"].append(
                    file
                )

            if "agent" in lower:

                architecture["agents"].append(
                    file
                )

        return architecture