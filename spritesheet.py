class SpriteSheet(): #A class for spritesheets, for animated sprites or multiple objects or anything a spritesheet is used for.
    def __init__(self, image, rows, columns):
        self.image = image
        self.columns = columns
        self.rows = rows
        self.width = self.image.get_width()//self.columns #calculate width of single row and single column
        self.height = self.image.get_height()//self.rows
    def get_frame(self, row, column): #get a frame using 0-index width and row of frame
        return self.image.subsurface((column * self.width, row * self.height, self.width, self.height))
