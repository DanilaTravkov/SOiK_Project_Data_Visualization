from .node import Node

class Edge:
    def __init__(self,
                id: int,
                source: Node,
                target: Node,
                distance_km: int,
                travel_time_min: int
            ):
        self.__id = id,
        self.__source = source,
        self.__target = target,
        self.__distance_km = distance_km,
        self.__travel_time_min = travel_time_min

    @property
    def id(self):
        return self.__id
    
    @id.setter
    def id(self, value):
        if isinstance(value, int):
            self.__id = value
        else:
            raise TypeError("id should be of type int")
        
    @property
    def source(self):
        return self.__source
    
    @source.setter
    def source(self, value):
        if isinstance(value, Node):
            self.__source = value
        else:
            raise TypeError("source should be of type Node")
    
    @property
    def target(self):
        return self.__target
    
    @target.setter
    def target(self, value):
        if isinstance(value, Node):
            self.__target = value
        else:
            raise TypeError("target should be of type Node")
    
    @property
    def distance_km(self):
        return self.__distance_km
    
    @distance_km.setter
    def target(self, value):
        if isinstance(value, int):
            self.__distance_km = value
        else:
            raise TypeError("target should be of type Node")

    @property
    def travel_time_min(self):
        return self.__travel_time_min
    
    @travel_time_min.setter
    def target(self, value):
        if isinstance(value, int):
            self.__travel_time_min = value
        else:
            raise TypeError("target should be of type Node")