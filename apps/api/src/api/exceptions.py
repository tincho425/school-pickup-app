

class SchoolNotFoundException(Exception):
  """Exception raised when a school is not found."""
  def __init__(self, school_id: int):
      self.school_id = school_id
      super().__init__(f"School with ID {school_id} not found.")