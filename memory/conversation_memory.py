class ConversationMemory:

    def __init__(self):

        self.history = []

    def add_message(
        self,
        role,
        content
    ):

        self.history.append(
            {
                "role": role,
                "content": content
            }
        )

    def add(self, item):

        self.history.append(item)

    def get_all(self):

        return self.history

    def get_context(self):

        text = ""

        for item in self.history:

            text += f"{item}\n"

        return text