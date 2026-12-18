class CodeNavigator:

    def find_function(

        self,

        index,

        function_name
    ):

        results = []

        for file, data in index.items():

            if function_name in data["functions"]:

                results.append(file)

        return results