from typing import List


class Node:

    def __init__(
        self,
        id: int,
        type: str,
        name: str,
        address: str
    ):
        self.__id = id
        self.__type = type
        self.__name = name
        self.__address = address

    @property
    def id(self):
        return self.__id

    @id.setter
    def id(self, value: int):
        if isinstance(value, int):
            self.__id = id
        else:
            raise TypeError('Id must be type of int')
        
    @property
    def name(self):
        return self.__name
    
    @name.setter
    def name(self, value: str):
        if isinstance(value, str):
            self.__name = value
        else:
            raise TypeError('Value must be type of str')
        
    @property
    def type(self):
        return self.__type
    
    @name.setter
    def name(self, value: str):
        if isinstance(value, str):
            self.__type = value
        else:
            raise TypeError('Value must be type of str')
        
    @property
    def address(self):
        return self.__address
    
    @address.setter
    def address(self, value: str):
        if isinstance(value, str):
            self.__address = value
        else:
            raise TypeError('Value must be type of str')
