class SpriteSheet():
    def __init__(self, image, rows, columns):
        self.image = image
        self.columns = columns
        self.rows = rows
        self.width = self.image.get_width()//self.columns
        self.height = self.image.get_height()//self.rows
    def get_frame(self, row, column):
        return self.image.subsurface((column * self.width, row * self.height, self.width, self.height))