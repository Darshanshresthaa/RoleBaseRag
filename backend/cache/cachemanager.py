import time
class CacheManager:

    def __init__(self):
        self.cache = {}


    def set(self,key,value):

        self.cache[key] = {
            'values':value,
            'expire_time':time.time()+10
        }

        return{
                'message':'Cache Store',
                'information':self.cache[key]
            }
    
    def get(self,key):

        if key in self.cache:

            current_time = time.time()
            expire_time = self.cache[key]['expire_time']

            # if current_time 
            return{
                'message':'Cache Hit',
                'information':self.cache[key]
                }

        return{
            'message':'User Not Found',

        }        

    def delete(self,key):

        if key in self.cache:

            remove_user = self.cache.pop(key)

            if key in self.cache:
                return{
                    'message':'Error removing the user'
                }

            return{
                'message':'User remove from Cache',
                'remove_user':remove_user
            }


        return{
            'message':'user not found'
        }



    def clear_cache(self):

        self.cache.clear()

        return{
            'message':'Cache Empty',
            'cache':self.cache
        }



cache = CacheManager()

cache.set("student:1", {"name": "John", "age": 20})
cache.set("student:2", {"name": "Alex", "age": 22})

print(cache.get("student:1"))

print(cache.delete("student:2"))

print(cache.clear_cache())